# Chapter

Django-based AI study workspace with authentication, file extraction, Gemini-generated study material, study planning, and PDF summary export.

## 1. Create the environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

## 3. Configure `.env`

Copy `.env.example` to `.env`.

Add a valid `GEMINI_API_KEY`.

For MySQL, set:

```text
MYSQL_DATABASE=genstudy
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
```

If `MYSQL_DATABASE` is left empty, the project uses SQLite for local development.

## 4. Run migrations

```bash
python manage.py migrate
```

Create an admin account if needed:

```bash
python manage.py createsuperuser
```

## 5. Start the server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

## Main routes

- `/` — Home
- `/accounts/login/` — Login
- `/accounts/register/` — Registration
- `/upload/` — Authenticated upload page
- `/study/` — Authenticated study workspace
- `/planner/` — Study planner
- `/about/` — About
- `/admin/` — Django admin

## Notes

- Supported uploads: PDF, DOCX, PPTX, TXT.
- Maximum upload size: 15 MB.
- Uploaded study materials are associated with the logged-in user.
- Summary PDF downloads are restricted to the owner.
- The Gemini model defaults to `gemini-3.8-flash` and can be changed with `GEMINI_MODEL`.
