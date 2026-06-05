from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import json

from .models import ResumeAnalysis
from .forms import ResumeUploadForm
from .ai_service import extract_text_from_file, analyze_resume_with_claude


def index(request):
    """Landing page with upload form."""
    form = ResumeUploadForm()
    recent_analyses = ResumeAnalysis.objects.filter(
        status='completed'
    )[:5]
    return render(request, 'analyzer/index.html', {
        'form': form,
        'recent_analyses': recent_analyses,
    })


def upload_resume(request):
    """Handle resume upload and trigger analysis."""
    if request.method != 'POST':
        return redirect('index')

    form = ResumeUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return render(request, 'analyzer/index.html', {
            'form': form,
            'recent_analyses': ResumeAnalysis.objects.filter(status='completed')[:5],
        })

    # Create analysis record
    analysis = ResumeAnalysis(
        job_title=form.cleaned_data.get('job_title', ''),
        job_description=form.cleaned_data.get('job_description', ''),
        status='analyzing',
    )

    # Handle file or text input
    uploaded_file = form.cleaned_data.get('file')
    resume_text = form.cleaned_data.get('resume_text', '').strip()

    if uploaded_file:
        analysis.file = uploaded_file
        analysis.file_name = uploaded_file.name
        analysis.save()
        # Extract text from the saved file
        uploaded_file.seek(0)
        raw_text = extract_text_from_file(uploaded_file)
        analysis.raw_text = raw_text
    else:
        analysis.file_name = 'Pasted Text'
        analysis.raw_text = resume_text
        analysis.save()

    analysis.save()

    # Run analysis
    try:
        result = analyze_resume_with_claude(
            resume_text=analysis.raw_text,
            job_title=analysis.job_title,
            job_description=analysis.job_description,
        )
        analysis.overall_score = result['overall_score']
        analysis.summary = result.get('summary', '')
        analysis.section_scores = result.get('section_scores', {})
        analysis.skills_found = result.get('skills_found', [])
        analysis.skills_missing = result.get('skills_missing', [])
        analysis.strengths = result.get('strengths', [])
        analysis.improvements = result.get('improvements', [])
        analysis.keywords = result.get('keywords', [])
        analysis.ats_tips = result.get('ats_tips', [])
        analysis.status = 'completed'
    except Exception as e:
        analysis.status = 'failed'
        analysis.error_message = str(e)

    analysis.save()
    return redirect('results', pk=analysis.pk)


def results(request, pk):
    """Display analysis results."""
    analysis = get_object_or_404(ResumeAnalysis, pk=pk)
    return render(request, 'analyzer/results.html', {
        'analysis': analysis,
    })


def history(request):
    """Show all past analyses."""
    analyses = ResumeAnalysis.objects.all()[:20]
    return render(request, 'analyzer/history.html', {
        'analyses': analyses,
    })


def delete_analysis(request, pk):
    """Delete an analysis record."""
    analysis = get_object_or_404(ResumeAnalysis, pk=pk)
    if request.method == 'POST':
        analysis.delete()
        messages.success(request, 'Analysis deleted.')
    return redirect('history')
