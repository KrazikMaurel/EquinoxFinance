"""
Landing page URL configuration.
"""
from django.urls import path
from . import views

app_name = 'landing'

urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('privacidad/', views.PrivacyView.as_view(), name='privacy'),
    path('terminos/', views.TermsView.as_view(), name='terms'),
    path('preguntas-frecuentes/', views.FAQView.as_view(), name='faq'),
    # v3.59: combined B2B services hub for the MVP + Franchise offers. The
    # original two banners used to live on the homepage; they were moved here
    # to declutter the marketing flow on /. The homepage now shows a single
    # gradient-free banner that links here.
    path('servicios/', views.ServicesView.as_view(), name='services'),
    path('franquicia/', views.FranchiseView.as_view(), name='franchise'),
    # v3.24: B2B contact form (replaces every mailto: CTA on /franquicia/)
    path('franquicia/contacto/', views.FranchiseContactView.as_view(), name='franchise_contact'),
    path('franquicia/contacto/gracias/', views.FranchiseContactThanksView.as_view(), name='franchise_contact_thanks'),
    # v3.53: generic feedback / support form. Open to any visitor.
    path('contacto/', views.ContactView.as_view(), name='contact'),
    path('contacto/gracias/', views.ContactThanksView.as_view(), name='contact_thanks'),
    # v3.53: MVP-build service landing + contact form. Mirrors /franquicia/.
    path('mvp/', views.MVPLandingView.as_view(), name='mvp'),
    path('mvp/contacto/', views.MVPContactView.as_view(), name='mvp_contact'),
    path('mvp/contacto/gracias/', views.MVPContactThanksView.as_view(), name='mvp_contact_thanks'),
]
