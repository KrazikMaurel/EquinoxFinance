"""
Content/Course URL configuration.
"""
from django.urls import path
from . import views

app_name = 'content'

urlpatterns = [
    # Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),

    # Lesson list
    path('lecciones/', views.LessonListView.as_view(), name='lesson_list'),

    # Lesson detail
    path('leccion/<slug:slug>/', views.LessonDetailView.as_view(), name='lesson_detail'),

    # v3.41: Downloadable PDF lesson guide. 404s when the lesson has no
    # curated guide yet (only Lesson 1 ships in v3.41).
    path('leccion/<slug:slug>/guia.pdf', views.LessonGuideDownloadView.as_view(), name='lesson_guide_download'),

    # Mark lesson complete
    path('leccion/<int:lesson_id>/completar/', views.MarkLessonCompleteView.as_view(), name='mark_complete'),

    # Resource download
    path('recurso/<int:resource_id>/descargar/', views.ResourceDownloadView.as_view(), name='resource_download'),

    # Progress summary
    path('progreso/', views.ProgressSummaryView.as_view(), name='progress_summary'),

    # Certificate
    path('certificado/', views.CertificateRequestView.as_view(), name='certificate_request'),
    path('certificado/<str:certificate_id>/descargar/', views.CertificateDownloadView.as_view(), name='certificate_download'),
]
