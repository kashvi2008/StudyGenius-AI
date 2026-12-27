import os
from xml.sax.saxutils import escape

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from .models import StudyMaterial


@login_required
def export_summary_pdf(request, material_id):
    material = get_object_or_404(
        StudyMaterial,
        id=material_id,
        user=request.user,
    )

    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    response = HttpResponse(content_type="application/pdf")

    safe_name = os.path.splitext(material.file_name)[0]
    safe_name = "".join(
        char if char.isalnum() or char in " -_" else "_"
        for char in safe_name
    ).strip() or "study_material"

    response["Content-Disposition"] = (
        f'attachment; filename="{safe_name}_summary.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()
    styles["Title"].alignment = TA_CENTER

    story = [
        Paragraph("Chapter — Summary", styles["Title"]),
        Spacer(1, 20),
        Paragraph(escape(material.file_name), styles["Heading2"]),
        Spacer(1, 15),
    ]

    summary = material.summary or "No summary available."

    for paragraph in summary.splitlines():
        if paragraph.strip():
            story.append(
                Paragraph(
                    escape(paragraph.strip()),
                    styles["BodyText"],
                )
            )
            story.append(Spacer(1, 8))

    document.build(story)
    return response
