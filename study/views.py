import json
import os

from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render

from .ai import generate_study_material
from .models import StudyMaterial


ALLOWED_EXTENSIONS = {".pdf", ".docx", ".pptx", ".txt"}
MAX_UPLOAD_SIZE = 15 * 1024 * 1024


@login_required
def study_home(request):
    return render(request, "upload.html")


@login_required
def upload_material(request):
    if request.method != "POST":
        return render(request, "upload.html")

    uploaded_file = request.FILES.get("notes")

    if not uploaded_file:
        return render(request, "upload.html", {"error": "Please select a file."})

    if uploaded_file.size > MAX_UPLOAD_SIZE:
        return render(
            request,
            "upload.html",
            {"error": "File is too large. Maximum size is 15 MB."},
        )

    extension = os.path.splitext(uploaded_file.name)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        return render(
            request,
            "upload.html",
            {"error": "Unsupported file format. Use PDF, DOCX, PPTX or TXT."},
        )

    fs = FileSystemStorage()
    filename = fs.save(uploaded_file.name, uploaded_file)
    file_path = fs.path(filename)

    try:
        from .extractors import extract_text

        extracted_text = extract_text(file_path)
        if not extracted_text.strip():
            raise ValueError("No readable text was found in this file.")

        try:
            flashcard_count = int(request.POST.get("flashcard_count", 10))
            quiz_count = int(request.POST.get("quiz_count", 10))
        except (TypeError, ValueError):
            flashcard_count = 10
            quiz_count = 10

        flashcard_count = max(1, min(flashcard_count, 100))
        quiz_count = max(1, min(quiz_count, 100))

        difficulty = request.POST.get("difficulty", "easy").lower()
        if difficulty not in {"easy", "medium", "hard"}:
            difficulty = "easy"

        options = {
            "summary": request.POST.get("summary") == "1",
            "flashcards": request.POST.get("flashcards") == "1",
            "quiz": request.POST.get("quiz") == "1",
            "revision": request.POST.get("revision") == "1",
            "planner": request.POST.get("planner") == "1",
            "export_pdf": request.POST.get("export_pdf") == "1",
        }
        print("SENDING TEXT TO GEMINI NOW", flush=True)
        study_material = generate_study_material(
            extracted_text,
            difficulty=difficulty,
            flashcard_count=flashcard_count,
            quiz_count=quiz_count,
            include_summary=options["summary"],
            include_flashcards=options["flashcards"],
            include_quiz=options["quiz"],
            include_revision=options["revision"],
        )
        print("GEMINI RESPONSE RECEIVED", flush=True)

        saved_material = StudyMaterial.objects.create(
            user=request.user,
            file=filename,
            file_name=uploaded_file.name,
            extracted_text=extracted_text,
            summary=study_material.get("summary", ""),
            flashcards=study_material.get("flashcards", []),
            quiz=study_material.get("quiz", []),
            revision_notes=json.dumps(study_material.get("revision_notes", [])),
        )

    except Exception as exc:
        if fs.exists(filename):
            fs.delete(filename)

        if isinstance(exc, RuntimeError) and "temporarily busy" in str(exc).lower():
            error_message = str(exc)
        else:
            error_message = f"Could not generate study material: {exc}"

        return render(
            request,
            "upload.html",
            {"error": error_message},
        )

    return render(
        request,
        "result.html",
        {
            "material_id": saved_material.id,
            "file_name": uploaded_file.name,
            "difficulty": difficulty,
            "flashcard_count": flashcard_count,
            "quiz_count": quiz_count,
            "options": options,
            "summary": saved_material.summary,
            "revision_notes": study_material.get("revision_notes", []),
            "flashcards": saved_material.flashcards,
            "quiz": saved_material.quiz,
        },
    )
