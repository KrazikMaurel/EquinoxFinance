"""v3.51 data migration: drop the "Lección Bonus" framing from Lesson 10's
"Siguiente Lección" footer and from Lesson 11's description.

A user reported in bugs.md that the "Siguiente: Lección Bonus" label at the
end of Lesson 10 was outdated wording. Lesson 11 (Seguridad y Buenas
Prácticas con IA) is part of the paid track and the natural next step
after the certificate course, not a "bonus" add-on. The label is now
"Siguiente Lección · Seguridad" with a corresponding description rewrite,
matching the wording shipped in `seed_lessons.py` (which is the source of
truth for new installs).

This migration mutates only the affected substrings inside the existing
Lesson rows so re-seeding is not required.
"""
from django.db import migrations


# Lesson 10 footer: outdated -> v3.51 wording. Both strings are pasted
# verbatim from the seed file so the migration is idempotent — running
# it twice produces the same result, and running it on a row that
# already has the new wording is a no-op.
LESSON_10_OLD_LABEL = (
    '<span class="text-indigo-200 text-base font-semibold uppercase '
    'tracking-wider">Siguiente: Lección Bonus</span>'
)
LESSON_10_NEW_LABEL = (
    '<span class="text-indigo-200 text-base font-semibold uppercase '
    'tracking-wider">Siguiente Lección · Seguridad</span>'
)

LESSON_10_OLD_BODY = (
    'Antes de terminar el curso, completa la lección bonus sobre cómo '
    'proteger tu información al trabajar con asistentes de inteligencia '
    'artificial.'
)
LESSON_10_NEW_BODY = (
    'Aprende a proteger tu información y la de tu empresa cuando '
    'trabajas con asistentes de IA. Es el siguiente paso para llevar '
    'tu trabajo profesional al estándar real.'
)

LESSON_11_OLD_DESC = (
    'Lección bonus esencial: aprende qué datos nunca debes compartir '
    'con IA, cómo crear archivos ficticios para proteger información '
    'sensible, y las mejores prácticas de seguridad que todo profesional '
    'debe seguir al trabajar con asistentes de inteligencia artificial.'
)
LESSON_11_NEW_DESC = (
    'Lección esencial de seguridad: aprende qué datos nunca debes '
    'compartir con IA, cómo crear archivos ficticios para proteger '
    'información sensible, y las mejores prácticas que todo profesional '
    'debe seguir al trabajar con asistentes de inteligencia artificial.'
)


def drop_bonus_wording(apps, schema_editor):
    Lesson = apps.get_model('content', 'Lesson')

    # Lesson 10: the footer CTA inside the lesson body.
    try:
        l10 = Lesson.objects.get(number=10)
    except Lesson.DoesNotExist:
        l10 = None
    if l10 and l10.content:
        content = l10.content
        content = content.replace(LESSON_10_OLD_LABEL, LESSON_10_NEW_LABEL)
        content = content.replace(LESSON_10_OLD_BODY, LESSON_10_NEW_BODY)
        if content != l10.content:
            l10.content = content
            l10.save(update_fields=['content'])

    # Lesson 11: description shown in lesson lists + admin.
    try:
        l11 = Lesson.objects.get(number=11)
    except Lesson.DoesNotExist:
        l11 = None
    if l11 and l11.description == LESSON_11_OLD_DESC:
        l11.description = LESSON_11_NEW_DESC
        l11.save(update_fields=['description'])


def restore_bonus_wording(apps, schema_editor):
    """Reverse the migration. Useful only for rollback testing."""
    Lesson = apps.get_model('content', 'Lesson')

    try:
        l10 = Lesson.objects.get(number=10)
    except Lesson.DoesNotExist:
        l10 = None
    if l10 and l10.content:
        content = l10.content
        content = content.replace(LESSON_10_NEW_LABEL, LESSON_10_OLD_LABEL)
        content = content.replace(LESSON_10_NEW_BODY, LESSON_10_OLD_BODY)
        if content != l10.content:
            l10.content = content
            l10.save(update_fields=['content'])

    try:
        l11 = Lesson.objects.get(number=11)
    except Lesson.DoesNotExist:
        l11 = None
    if l11 and l11.description == LESSON_11_NEW_DESC:
        l11.description = LESSON_11_OLD_DESC
        l11.save(update_fields=['description'])


class Migration(migrations.Migration):

    dependencies = [
        ('content', '0003_alter_lessonresource_file'),
    ]

    operations = [
        migrations.RunPython(drop_bonus_wording, reverse_code=restore_bonus_wording),
    ]
