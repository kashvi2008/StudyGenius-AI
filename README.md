# StudyGenius AI 📚
### Learn Smarter. Revise Faster. Achieve More.

StudyGenius AI is an AI-powered study companion built with Django and Google Gemini AI.

It transforms uploaded study materials into structured learning resources, helping students study more efficiently.

## Features

- Upload PDF, DOCX, PPTX and TXT files.
- Extract text from study materials.
- Generate AI-powered summaries.
- Create revision notes.
- Generate flashcards.
- Generate interactive quizzes.
- Customize quiz difficulty and question count.
- Organize study sessions using the study planner.
- Export study summaries as PDF.

## Tech Stack

- Python
- Django
- HTML, CSS and JavaScript
- Google Gemini AI
- SQLite
- PDFPlumber
- python-docx
- python-pptx

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/kashvi2008/StudyGenius-AI.git
cd StudyGenius-AI
```

### 2. Create and activate a virtual environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

DJANGO_SECRET_KEY=replace-this-with-a-secure-secret-key
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,testserver
```

`GEMINI_API_KEY` is required. `GEMINI_MODEL` is optional and defaults to `gemini-3.5-flash-lite`.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.