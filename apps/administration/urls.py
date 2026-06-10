"""
Administration panel URL configuration.
"""
from django.urls import path
from . import views

app_name = 'administration'

urlpatterns = [
    # Dashboard
    path('', views.AdminDashboardView.as_view(), name='dashboard'),

    # Lessons management
    path('lecciones/', views.AdminLessonListView.as_view(), name='lesson_list'),
    path('lecciones/crear/', views.AdminLessonCreateView.as_view(), name='lesson_create'),
    path('lecciones/generar-ia/', views.AdminLessonGenerateView.as_view(), name='lesson_generate_ai'),
    path('lecciones/<int:pk>/editar/', views.AdminLessonEditView.as_view(), name='lesson_edit'),

    # Users management
    path('usuarios/', views.AdminUserListView.as_view(), name='user_list'),
    path('usuarios/<int:pk>/', views.AdminUserDetailView.as_view(), name='user_detail'),

    # Analytics
    path('analytics/', views.AdminAnalyticsView.as_view(), name='analytics'),

    # Communication: send broadcast emails to selected users (v3.13)
    path('comunicacion/', views.AdminCommunicationView.as_view(), name='communication'),
    path('comunicacion/enviar/', views.AdminCommunicationSendView.as_view(), name='communication_send'),

    # v3.26: Franchise inquiries + AI proposal generator
    path('solicitudes/', views.AdminFranchiseListView.as_view(), name='franchise_list'),
    path('solicitudes/<int:pk>/', views.AdminFranchiseDetailView.as_view(), name='franchise_detail'),
    path('solicitudes/<int:pk>/generar-propuesta/', views.AdminFranchiseGenerateProposalView.as_view(), name='franchise_generate_proposal'),
    path('solicitudes/propuesta/<int:pk>/pdf/', views.AdminFranchiseProposalPDFView.as_view(), name='franchise_proposal_pdf'),
    # v3.29: send proposal directly from the platform with PDF attached
    path('solicitudes/<int:pk>/enviar-propuesta/<int:proposal_pk>/',
         views.AdminFranchiseSendProposalView.as_view(),
         name='franchise_send_proposal'),
    # v3.68: refine an existing AI proposal with free-form admin instructions
    path('solicitudes/<int:pk>/refinar-propuesta/<int:proposal_pk>/',
         views.AdminFranchiseRefineProposalView.as_view(),
         name='franchise_refine_proposal'),

    # v3.53: MVP-build inquiries + contact messages.
    path('mvps/', views.AdminMVPListView.as_view(), name='mvp_list'),
    path('mvps/<int:pk>/', views.AdminMVPDetailView.as_view(), name='mvp_detail'),
    path('mvps/<int:pk>/toggle/', views.AdminMVPToggleHandledView.as_view(), name='mvp_toggle_handled'),
    # v3.54: AI proposal generator + PDF + email send for MVP inquiries.
    path('mvps/<int:pk>/generar-propuesta/',
         views.AdminMVPGenerateProposalView.as_view(),
         name='mvp_generate_proposal'),
    path('mvps/propuesta/<int:pk>/pdf/',
         views.AdminMVPProposalPDFView.as_view(),
         name='mvp_proposal_pdf'),
    path('mvps/<int:pk>/enviar-propuesta/<int:proposal_pk>/',
         views.AdminMVPSendProposalView.as_view(),
         name='mvp_send_proposal'),
    # v3.68: refine an existing AI proposal with free-form admin instructions
    path('mvps/<int:pk>/refinar-propuesta/<int:proposal_pk>/',
         views.AdminMVPRefineProposalView.as_view(),
         name='mvp_refine_proposal'),
    path('mensajes/', views.AdminContactListView.as_view(), name='contact_list'),
    path('mensajes/<int:pk>/', views.AdminContactDetailView.as_view(), name='contact_detail'),
    path('mensajes/<int:pk>/toggle/', views.AdminContactToggleHandledView.as_view(), name='contact_toggle_handled'),
    path('mensajes/<int:pk>/testimonio/', views.AdminContactTestimonialView.as_view(), name='contact_testimonial'),
]
