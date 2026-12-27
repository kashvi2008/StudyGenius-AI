from django.urls import path
from . import views
from .pdf_export import export_summary_pdf

urlpatterns = [
    path('', views.study_home, name='study_home'),
    path('upload/', views.upload_material, name='upload_material'),
    path(
        "export/summary/<int:material_id>/",
        export_summary_pdf,
        name="export_summary_pdf"
    ),

]