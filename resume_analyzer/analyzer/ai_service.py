import json
import re
from django.conf import settings



def extract_text_from_file(uploaded_file):
    """Extract text content from uploaded file."""
    file_name = uploaded_file.name.lower()

    if file_name.endswith('.txt'):
        content = uploaded_file.read()
        try:
            return content.decode('utf-8')
        except UnicodeDecodeError:
            return content.decode('latin-1')

    elif file_name.endswith('.pdf'):
        try:
            import PyPDF2
            uploaded_file.seek(0)
            reader = PyPDF2.PdfReader(uploaded_file)
            text = ''
            for page in reader.pages:
                text += page.extract_text() + '\n'
            return text.strip()
        except ImportError:
            return "[PDF parsing requires PyPDF2. Install with: pip install PyPDF2]"
        except Exception as e:
            return f"[Could not extract PDF text: {str(e)}]"

    elif file_name.endswith(('.doc', '.docx')):
        try:
            import docx
            from io import BytesIO
            uploaded_file.seek(0)
            doc = docx.Document(BytesIO(uploaded_file.read()))
            return '\n'.join([para.text for para in doc.paragraphs if para.text])
        except ImportError:
            return "[DOCX parsing requires python-docx. Install with: pip install python-docx]"
        except Exception as e:
            return f"[Could not extract DOCX text: {str(e)}]"

    return "[Unsupported file format]"


def analyze_resume_with_claude(resume_text, job_title='', job_description=''):
    """
    Call Anthropic API to analyze the resume.
    Returns a structured dict with analysis results.
    """
    import urllib.request
    import urllib.error

    api_key = settings.ANTHROPIC_API_KEY
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY is not configured in settings.")

    job_context = ""
    if job_title or job_description:
        job_context = f"\n\nTarget Job Context:\n"
        if job_title:
            job_context += f"Job Title: {job_title}\n"
        if job_description:
            job_context += f"Job Description:\n{job_description}\n"

    prompt = f"""You are an expert resume analyzer and career coach. Analyze the following resume{' for the specified job' if job_context else ''} and provide a comprehensive, actionable analysis.

Resume Text:
---
{resume_text}
---
{job_context}

Respond ONLY with a valid JSON object (no markdown, no backticks, no preamble) with exactly this structure:
{{
  "overall_score": <integer 0-100>,
  "summary": "<2-3 sentence executive summary of the resume's strengths and main areas to improve>",
  "section_scores": {{
    "contact_info": <0-100>,
    "work_experience": <0-100>,
    "education": <0-100>,
    "skills": <0-100>,
    "formatting": <0-100>,
    "impact_metrics": <0-100>
  }},
  "skills_found": ["<skill1>", "<skill2>", ...],
  "skills_missing": ["<skill1>", "<skill2>", ...],
  "strengths": [
    {{"title": "<strength title>", "detail": "<explanation>"}},
    ...
  ],
  "improvements": [
    {{"title": "<improvement title>", "detail": "<specific actionable advice>", "priority": "<high|medium|low>"}},
    ...
  ],
  "keywords": ["<keyword1>", "<keyword2>", ...],
  "ats_tips": ["<tip1>", "<tip2>", ...]
}}

Rules:
- overall_score: holistic quality score (content, impact, relevance, formatting)
- skills_found: up to 15 technical/soft skills actually present in the resume
- skills_missing: up to 10 important skills missing{f' for the {job_title} role' if job_title else ' for a competitive resume'}
- strengths: 3-5 specific things done well, with concrete details
- improvements: 4-6 actionable improvements ordered by impact, each with a clear title and specific advice
- keywords: 10-15 strong keywords/phrases present in the resume
- ats_tips: 3-5 ATS optimization tips specific to this resume
- Be specific, not generic. Reference actual content from the resume."""

    payload = json.dumps({
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 2000,
        "messages": [{"role": "user", "content": prompt}]
    }).encode('utf-8')

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        raise Exception(f"Anthropic API error {e.code}: {error_body}")

    # Extract text from response
    content_blocks = data.get('content', [])
    raw_text = ''.join(
        block.get('text', '') for block in content_blocks
        if block.get('type') == 'text'
    )

    # Parse JSON — strip any accidental markdown fences
    clean = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw_text.strip(), flags=re.MULTILINE)
    result = json.loads(clean)

    # Validate and sanitize
    result['overall_score'] = max(0, min(100, int(result.get('overall_score', 50))))

    for key in ['skills_found', 'skills_missing', 'keywords', 'ats_tips']:
        if not isinstance(result.get(key), list):
            result[key] = []

    for key in ['strengths', 'improvements']:
        if not isinstance(result.get(key), list):
            result[key] = []

    if not isinstance(result.get('section_scores'), dict):
        result['section_scores'] = {}

    return result
