# ResumeIQ — AI Resume Analyzer

A Django web application that uses the Anthropic Claude API to analyze resumes and provide actionable feedback.

## Features

- **AI-Powered Analysis** — Uses Claude to score and evaluate resumes
- **Multi-format Support** — Upload PDF, DOCX, DOC, or TXT files, or paste text directly
- **Job-Targeted Analysis** — Provide a job title & description for tailored skill gap analysis
- **Section Scores** — Breakdown scores for contact info, work experience, education, skills, formatting, and impact metrics
- **Skills Analysis** — Skills found vs. recommended skills to add
- **ATS Optimization Tips** — Tips to improve applicant tracking system compatibility
- **Analysis History** — View and manage past analyses

## Setup

### 1. Clone and create virtual environment

```bash
cd resume_analyzer
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Or create a `.env` file and load it, or set it directly in `resume_analyzer/settings.py`.

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. (Optional) Create a superuser for the admin panel

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000 in your browser.

## Project Structure

```
resume_analyzer/
├── manage.py
├── requirements.txt
├── resume_analyzer/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── analyzer/                 # Main app
    ├── models.py             # ResumeAnalysis model
    ├── views.py              # Upload, results, history views
    ├── forms.py              # Upload form with validation
    ├── ai_service.py         # Anthropic API integration
    ├── urls.py               # App URL routing
    ├── admin.py              # Admin panel config
    └── templates/analyzer/
        ├── base.html         # Base layout
        ├── index.html        # Upload page
        ├── results.html      # Analysis results
        └── history.html      # Past analyses
```

## Environment Variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (required) |
| `DEBUG` | Set to `False` in production |

## Admin Panel

Visit http://127.0.0.1:8000/admin/ to manage analyses through the Django admin interface.
