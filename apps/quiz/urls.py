"""
Quiz URL configuration.
"""
from django.urls import path
from . import views

app_name = 'quiz'

urlpatterns = [
    # Start quiz
    path('leccion/<slug:lesson_slug>/iniciar/', views.QuizStartView.as_view(), name='quiz_start'),

    # Take quiz
    path('leccion/<slug:lesson_slug>/intento/<int:attempt_id>/', views.QuizTakeView.as_view(), name='quiz_take'),

    # Quiz results
    path('leccion/<slug:lesson_slug>/resultados/<int:attempt_id>/', views.QuizResultsView.as_view(), name='quiz_results'),

    # Quiz history
    path('leccion/<slug:lesson_slug>/historial/', views.QuizResultsHistoryView.as_view(), name='quiz_results_history'),
]
