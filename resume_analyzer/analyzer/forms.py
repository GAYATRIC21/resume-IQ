from django import forms
from .models import ResumeAnalysis


class ResumeUploadForm(forms.ModelForm):
    resume_text = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Or paste your resume text here...',
            'rows': 8,
        }),
        required=False,
        label='Paste Resume Text'
    )

    class Meta:
        model = ResumeAnalysis
        fields = ['file', 'job_title', 'job_description']
        widgets = {
            'job_title': forms.TextInput(attrs={
                'placeholder': 'e.g. Senior Software Engineer',
            }),
            'job_description': forms.Textarea(attrs={
                'placeholder': 'Paste the job description here for targeted analysis...',
                'rows': 5,
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        file = cleaned_data.get('file')
        resume_text = cleaned_data.get('resume_text')

        if not file and not resume_text:
            raise forms.ValidationError(
                'Please upload a resume file or paste resume text.'
            )

        return cleaned_data

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (5MB max)
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError('File size must be under 5MB.')

            # Check file type
            allowed_types = [
                'application/pdf',
                'application/msword',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                'text/plain',
            ]
            if hasattr(file, 'content_type') and file.content_type not in allowed_types:
                # Also allow by extension
                name = file.name.lower()
                if not any(name.endswith(ext) for ext in ['.pdf', '.doc', '.docx', '.txt']):
                    raise forms.ValidationError(
                        'Unsupported file type. Please upload PDF, DOC, DOCX, or TXT.'
                    )
        return file
