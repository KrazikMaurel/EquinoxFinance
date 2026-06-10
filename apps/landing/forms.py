"""
Landing app forms.

v3.24: FranchiseInquiryForm captures B2B platform-licensing leads at
/franquicia/contacto/.
v3.53: two new forms.
- ContactMessageForm: generic feedback/support form at /contacto/ for any
  visitor (open form, not paid-gated).
- MVPInquiryForm: MVP-build leads at /mvp/contacto/ for startup founders
  who want YoCode to build their MVP. Mirrors the franchise pattern.
"""
from django import forms

from .models import FranchiseInquiry, ContactMessage, MVPInquiry


# Reusable Tailwind class string for every text/email/select/textarea field
# across these three forms. Keeps the visual contract consistent.
_FIELD_CLASS = (
    'w-full px-4 py-3 border border-slate-300 rounded-xl '
    'focus:ring-2 focus:ring-brand-500 focus:border-brand-500 '
    'text-base bg-white'
)


class FranchiseInquiryForm(forms.ModelForm):
    """Public-facing contact form for franchise prospects.

    Two fields are required (full_name + email). Everything else is
    optional but helps us pre-research the lead before the discovery call.
    """

    class Meta:
        model = FranchiseInquiry
        fields = [
            'full_name', 'email', 'organization', 'phone',
            'plan_interest', 'organization_type', 'timeline', 'message',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Tu nombre y apellido',
                'autocomplete': 'name',
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'tu@correo.com',
                'autocomplete': 'email',
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'organization': forms.TextInput(attrs={
                'placeholder': 'Nombre de tu empresa u organización',
                'autocomplete': 'organization',
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+52 55 1234 5678',
                'autocomplete': 'tel',
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'plan_interest': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'organization_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'timeline': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
            'message': forms.Textarea(attrs={
                'placeholder': '¿Qué quieres lanzar? ¿Cuántos alumnos esperas? Cualquier requerimiento especial.',
                'rows': 4,
                'class': 'w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 focus:border-brand-500 text-base bg-white',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The "Tipo de organización" and "Cuándo quieren empezar" selects
        # need a friendly empty placeholder. Plan interest defaults to
        # "No estoy seguro" so it doesn't need one.
        self.fields['organization_type'].empty_label = 'Selecciona uno...'
        self.fields['timeline'].empty_label = 'Selecciona uno...'
        # All fields except name + email are non-required at the form level.
        for name in ('organization', 'phone', 'organization_type', 'timeline', 'message'):
            self.fields[name].required = False


class ContactMessageForm(forms.ModelForm):
    """v3.53: public-facing contact / feedback / support form.

    v3.74: gained an optional `rating` (1-5 stars) so users can leave a
    public score with their message. Admin then reviews + flips
    `is_testimonial=True` to surface the entry on the homepage carousel.
    Rating uses a custom RadioSelect that the profile template renders as
    5 clickable star buttons (label-driven CSS, no JS).
    """

    class Meta:
        model = ContactMessage
        fields = ['full_name', 'email', 'subject', 'message', 'rating']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Tu nombre',
                'autocomplete': 'name',
                'class': _FIELD_CLASS,
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'tu@correo.com',
                'autocomplete': 'email',
                'class': _FIELD_CLASS,
            }),
            'subject': forms.Select(attrs={'class': _FIELD_CLASS}),
            'message': forms.Textarea(attrs={
                'placeholder': '¿Qué pasó o qué necesitas? Cuéntanos en detalle.',
                'rows': 5,
                'class': _FIELD_CLASS,
            }),
            # Rendered as 5 clickable star inputs in the profile template
            # (see profile.html). The select stays available for any other
            # caller that uses the default form rendering.
            'rating': forms.Select(attrs={'class': _FIELD_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Rating is optional at the form level — users may submit a bug
        # report or feature request without scoring.
        self.fields['rating'].required = False
        # Blank choice label so the dropdown variant reads clearly.
        self.fields['rating'].empty_label = 'Sin calificación'


class MVPInquiryForm(forms.ModelForm):
    """v3.53: public-facing form for startup founders requesting an MVP build.

    Mirrors `FranchiseInquiryForm`'s structure (name + email required,
    everything else optional context) but with MVP-relevant choices:
    stage, budget, idea_summary.
    """

    class Meta:
        model = MVPInquiry
        fields = [
            'full_name', 'email', 'company', 'phone',
            'stage', 'budget', 'timeline', 'idea_summary',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Tu nombre completo',
                'autocomplete': 'name',
                'class': _FIELD_CLASS,
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'tu@correo.com',
                'autocomplete': 'email',
                'class': _FIELD_CLASS,
            }),
            'company': forms.TextInput(attrs={
                'placeholder': 'Nombre del proyecto o de tu startup (opcional)',
                'autocomplete': 'organization',
                'class': _FIELD_CLASS,
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+52 55 1234 5678 (opcional)',
                'autocomplete': 'tel',
                'class': _FIELD_CLASS,
            }),
            'stage': forms.Select(attrs={'class': _FIELD_CLASS}),
            'budget': forms.Select(attrs={'class': _FIELD_CLASS}),
            'timeline': forms.Select(attrs={'class': _FIELD_CLASS}),
            'idea_summary': forms.Textarea(attrs={
                'placeholder': 'Ej: "Una app para freelancers donde puedan facturar y mandar recordatorios de pago automáticos por WhatsApp. Mi cliente ideal es un consultor de marketing con 3-10 clientes."',
                'rows': 5,
                'class': _FIELD_CLASS,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['timeline'].empty_label = 'Selecciona uno...'
        for name in ('company', 'phone', 'timeline'):
            self.fields[name].required = False
