from django.urls import path
from . import views

app_name = 'assistant'

urlpatterns = [
    # Main chat interface
    path('', views.ChatView.as_view(), name='chat'),
    path('sesion/<int:session_id>/', views.ChatView.as_view(), name='chat'),
    
    # API endpoints
    path('enviar/', views.SendMessageView.as_view(), name='send_message'),
    path('nueva-sesion/', views.NewSessionView.as_view(), name='new_session'),
    
    # History
    path('historial/', views.ChatHistoryView.as_view(), name='history'),
    path('eliminar/<int:session_id>/', views.DeleteSessionView.as_view(), name='delete_session'),
    # v3.14: GDPR/LFPDPPP "delete all my chat history"
    path('historial/eliminar-todo/', views.DeleteAllSessionsView.as_view(), name='delete_all_sessions'),

    # Admin diagnostics
    path('api-status/', views.APIStatusView.as_view(), name='api_status'),
]
