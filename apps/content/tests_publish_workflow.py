"""Functional tests for the admin draft preview + publish workflow.

These guard against the v2.85-v2.90 regressions:
  - LessonDetailView must allow admin/staff to preview drafts.
  - Regular paid users must NOT see drafts.
  - The admin edit form must actually save status changes (form validation
    must not reject valid data because of dropdown/model mismatches).
  - After publishing, a lesson with number > CERTIFICATE_LESSON_COUNT must
    appear on the public dashboard's "Herramientas reales" section.
"""
import re

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from apps.accounts.models import UserProfile
from apps.content.models import Lesson, LessonProgress


class AdminDraftPreviewAndPublishTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin@test.com', email='admin@test.com',
            password='testpass123', is_staff=True, is_superuser=True,
        )
        UserProfile.objects.filter(user=self.admin).update(has_paid=True, is_admin=True)

        self.regular = User.objects.create_user(
            username='user@test.com', email='user@test.com', password='testpass123',
        )
        UserProfile.objects.filter(user=self.regular).update(has_paid=True)

        self.draft = Lesson.objects.create(
            number=99, title='Draft 99', subtitle='preview test',
            description='d', content='<p>draft body</p>',
            status='draft', estimated_duration=10, order=99,
        )
        # Publish a "lesson 1" so previous-lesson lock check has a target
        Lesson.objects.create(
            number=1, title='L1', subtitle='-', description='-',
            content='-', status='published', estimated_duration=10, order=1,
        )

    def test_admin_can_preview_draft(self):
        self.client.login(username='admin@test.com', password='testpass123')
        r = self.client.get(reverse('content:lesson_detail', kwargs={'slug': self.draft.slug}))
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.context['admin_preview'])

    def test_regular_user_cannot_preview_draft(self):
        self.client.login(username='user@test.com', password='testpass123')
        r = self.client.get(reverse('content:lesson_detail', kwargs={'slug': self.draft.slug}))
        self.assertEqual(r.status_code, 404)

    def test_admin_can_flip_draft_to_published(self):
        self.client.login(username='admin@test.com', password='testpass123')
        edit_url = reverse('administration:lesson_edit', kwargs={'pk': self.draft.pk})
        r = self.client.get(edit_url)
        self.assertEqual(r.status_code, 200)

        form_data = {
            'number': self.draft.number, 'title': self.draft.title,
            'subtitle': self.draft.subtitle, 'description': self.draft.description,
            'content': self.draft.content, 'video_url': '',
            'ai_context': '', 'lesson_type': self.draft.lesson_type,
            'status': 'published', 'estimated_duration': 10, 'order': 99,
        }
        r = self.client.post(edit_url, form_data, follow=True)
        self.assertEqual(r.status_code, 200)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, 'published')

    def test_admin_preview_banner_only_when_not_published(self):
        # Once published, admin viewing should NOT show the banner
        self.draft.status = 'published'
        self.draft.save()
        self.client.login(username='admin@test.com', password='testpass123')
        r = self.client.get(reverse('content:lesson_detail', kwargs={'slug': self.draft.slug}))
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.context['admin_preview'])

    def test_lesson_edit_form_dropdown_options_match_model_choices(self):
        """The lesson_type <select> in the edit form must offer EXACTLY the
        choices defined on Lesson.LESSON_TYPE. Mismatched options cause
        ModelForm validation to silently reject every save (the v2.90 bug).
        """
        self.client.login(username='admin@test.com', password='testpass123')
        edit_url = reverse('administration:lesson_edit', kwargs={'pk': self.draft.pk})
        r = self.client.get(edit_url)
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()

        # Extract option values inside the lesson_type <select>
        select_match = re.search(
            r'<select[^>]*name="lesson_type"[^>]*>(.*?)</select>',
            html, re.DOTALL,
        )
        self.assertIsNotNone(select_match, 'lesson_type <select> not found')
        option_values = set(re.findall(r'<option[^>]*value="([^"]+)"', select_match.group(1)))

        model_values = {value for value, _label in Lesson.LESSON_TYPE}
        self.assertEqual(
            option_values, model_values,
            f'Form options {option_values} must match model choices {model_values}. '
            f'Mismatch causes ModelForm to reject every save silently.',
        )

    def test_publishing_a_practical_lesson_makes_it_visible_on_dashboard(self):
        """End-to-end regression: a draft lesson with lesson_type='practical'
        and number > 10 (i.e. number 16 from the v2.87 launch wave), when
        published via the admin edit form, must immediately appear on the
        paid user's dashboard inside the extra_lessons / "Herramientas reales"
        section. This is the exact scenario from the v2.90 bug report.
        """
        # Build the v2.87-shaped scenario: a draft lesson with number=16
        practical_draft = Lesson.objects.create(
            number=16, title='Lista del super (practical)',
            subtitle='regression test', description='d',
            content='<p>body</p>', lesson_type='practical', status='draft',
            estimated_duration=30, order=16,
        )

        # 1) Admin posts the form with status='published'
        self.client.login(username='admin@test.com', password='testpass123')
        edit_url = reverse('administration:lesson_edit', kwargs={'pk': practical_draft.pk})
        r = self.client.post(edit_url, {
            'number': 16, 'title': practical_draft.title,
            'subtitle': practical_draft.subtitle, 'description': practical_draft.description,
            'content': practical_draft.content, 'video_url': '',
            'ai_context': '', 'lesson_type': 'practical',
            'status': 'published', 'estimated_duration': 30, 'order': 16,
        }, follow=True)
        self.assertEqual(r.status_code, 200)

        # The save must actually have happened
        practical_draft.refresh_from_db()
        self.assertEqual(
            practical_draft.status, 'published',
            'The admin form should have saved status=published. If this fails, '
            'check that the form_invalid path is not silently swallowing errors.',
        )

        # 2) Regular paid user opens the dashboard — lesson must appear in extra_lessons
        self.client.logout()
        self.client.login(username='user@test.com', password='testpass123')
        r = self.client.get(reverse('content:dashboard'))
        self.assertEqual(r.status_code, 200)

        extra_numbers = [lp['lesson'].number for lp in r.context['extra_lessons']]
        self.assertIn(
            16, extra_numbers,
            'A published lesson with number=16 must appear in the dashboard\'s '
            f'extra_lessons section. Got: {extra_numbers}',
        )

    def test_form_invalid_lesson_type_does_not_silently_save(self):
        """Posting a lesson_type that is NOT one of the model's valid choices
        must NOT save the form (and ideally must surface visible errors).
        This locks in the lesson behaving consistently when the form is wrong.
        """
        self.client.login(username='admin@test.com', password='testpass123')
        edit_url = reverse('administration:lesson_edit', kwargs={'pk': self.draft.pk})
        original_status = self.draft.status

        # Submit with an invalid lesson_type ('text' was the v2.89 buggy default)
        r = self.client.post(edit_url, {
            'number': self.draft.number, 'title': self.draft.title,
            'subtitle': self.draft.subtitle, 'description': self.draft.description,
            'content': self.draft.content, 'video_url': '',
            'ai_context': '', 'lesson_type': 'text',  # NOT a valid choice
            'status': 'published', 'estimated_duration': 10, 'order': 99,
        })

        # Form must be re-rendered with errors (200, not 302 redirect-on-success)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.context['form'].errors)
        self.assertIn('lesson_type', r.context['form'].errors)

        # And critically: the draft status must NOT have changed
        self.draft.refresh_from_db()
        self.assertEqual(
            self.draft.status, original_status,
            'A form rejected for invalid lesson_type must not have flipped status.',
        )


class CourseSequentialLockingTest(TestCase):
    """v2.91 contract: sequential locking applies ONLY to course lessons
    1..CERTIFICATE_LESSON_COUNT. Lessons above that number ("Herramientas
    reales") are always unlocked, accessible without completing the course."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='paid@test.com', email='paid@test.com', password='testpass123',
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)
        # 12 published lessons: 10 course + 2 extras
        for i in range(1, 13):
            Lesson.objects.create(
                number=i, title=f'Lesson {i}', subtitle='-', description='-',
                content='-', status='published',
                lesson_type='foundation' if i <= 5 else 'practical',
                estimated_duration=10, order=i,
            )
        self.client.login(username='paid@test.com', password='testpass123')

    def test_dashboard_extras_are_never_locked(self):
        """Lessons 11+ on the dashboard must be is_locked=False even if the
        user has completed zero course lessons."""
        r = self.client.get(reverse('content:dashboard'))
        self.assertEqual(r.status_code, 200)
        for lp in r.context['extra_lessons']:
            self.assertFalse(
                lp['is_locked'],
                f'Extra lesson #{lp["lesson"].number} must be unlocked, was locked.',
            )

    def test_dashboard_course_lesson_2_locked_until_lesson_1_completed(self):
        """Course lesson 2 must be locked until course lesson 1 is completed
        (the original sequential rule still holds inside the 10-lesson course)."""
        r = self.client.get(reverse('content:dashboard'))
        course_by_number = {lp['lesson'].number: lp for lp in r.context['core_lessons']}
        self.assertTrue(
            course_by_number[2]['is_locked'],
            'Course lesson 2 must be locked when lesson 1 is not yet completed.',
        )

    def test_lesson_detail_extras_accessible_without_completing_course(self):
        """A regular paid user with zero progress can directly open lesson 11
        (an extra). The view must NOT redirect to the dashboard with a
        previous-lesson warning."""
        l11 = Lesson.objects.get(number=11)
        r = self.client.get(reverse('content:lesson_detail', kwargs={'slug': l11.slug}))
        self.assertEqual(
            r.status_code, 200,
            'Extra lesson 11 must be directly accessible without completing the course.',
        )

    def test_lesson_detail_course_lesson_2_redirects_when_1_not_done(self):
        """Direct access to course lesson 2 with no prior progress must
        redirect to the dashboard with the warning message."""
        l2 = Lesson.objects.get(number=2)
        r = self.client.get(reverse('content:lesson_detail', kwargs={'slug': l2.slug}))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse('content:dashboard'), r['Location'])


class ProgressSummaryCourseFocusTest(TestCase):
    """v2.91 contract: /curso/progreso/ stats are scoped to the 10 course
    lessons; extras live in their own context list."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='paid2@test.com', email='paid2@test.com', password='testpass123',
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)
        for i in range(1, 13):  # 10 course + 2 extras
            Lesson.objects.create(
                number=i, title=f'Lesson {i}', subtitle='-', description='-',
                content='-', status='published',
                lesson_type='foundation' if i <= 5 else 'practical',
                estimated_duration=10, order=i,
            )
        self.client.login(username='paid2@test.com', password='testpass123')

    def test_progress_stats_count_only_course_lessons(self):
        r = self.client.get(reverse('content:progress_summary'))
        self.assertEqual(r.status_code, 200)
        # total_lessons is the COURSE total (not the global total of 12)
        self.assertEqual(r.context['total_lessons'], 10)
        self.assertEqual(r.context['certificate_lesson_count'], 10)
        # Course list, operational list, and extras list are surfaced separately (v3.00).
        # Lesson 11 is in OPERATIONAL_LESSON_NUMBERS, so it lands in operational_lessons_progress.
        # Lesson 12 is a regular extra.
        self.assertEqual(len(r.context['course_lessons_progress']), 10)
        self.assertEqual(len(r.context['operational_lessons_progress']), 1,
                         'Lesson 11 should be classified as operational, not extra.')
        self.assertEqual(len(r.context['extra_lessons_progress']), 1,
                         'Only lesson 12 should land in extras (lesson 11 is operational).')
        # 0 completed -> can_get_certificate False
        self.assertFalse(r.context['can_get_certificate'])

    def test_completing_all_10_course_lessons_flips_can_get_certificate(self):
        for i in range(1, 11):
            LessonProgress.objects.create(
                user=self.user, lesson=Lesson.objects.get(number=i)
            ).mark_complete()
        r = self.client.get(reverse('content:progress_summary'))
        self.assertEqual(r.context['completed_count'], 10)
        self.assertEqual(r.context['progress_percentage'], 100)
        self.assertTrue(r.context['can_get_certificate'])

    def test_completing_extras_does_NOT_flip_can_get_certificate(self):
        """Marking the operational + extras lessons complete (without touching
        course lessons) must still leave can_get_certificate=False. The two
        non-course buckets are accounted for separately (v3.00 contract)."""
        for i in (11, 12):
            LessonProgress.objects.create(
                user=self.user, lesson=Lesson.objects.get(number=i)
            ).mark_complete()
        r = self.client.get(reverse('content:progress_summary'))
        self.assertEqual(r.context['completed_count'], 0,
                         'Course completion must not include operational or extras.')
        self.assertFalse(r.context['can_get_certificate'])
        # Lesson 11 is now classified as operational, lesson 12 as extra.
        self.assertEqual(r.context['operational_completed_count'], 1)
        self.assertEqual(r.context['extra_completed_count'], 1)


class OperationalTrackTest(TestCase):
    """v3.00 contract: lessons in OPERATIONAL_LESSON_NUMBERS (currently
    {11, 21}) live in their own dashboard section ('Trabajo profesional')
    between the certificate course and 'Herramientas reales' extras. They
    are never locked and never count toward the certificate.
    """

    def setUp(self):
        self.user = User.objects.create_user(
            username='ops@test.com', email='ops@test.com', password='testpass123',
        )
        UserProfile.objects.filter(user=self.user).update(has_paid=True)
        # 10 course + lesson 11 (operational) + lesson 12 (extra) + lesson 21 (operational)
        for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 21):
            Lesson.objects.create(
                number=i, title=f'Lesson {i}', subtitle='-', description='-',
                content='-', status='published',
                lesson_type='foundation' if i <= 5 else 'practical',
                estimated_duration=10, order=i,
            )
        self.client.login(username='ops@test.com', password='testpass123')

    def test_dashboard_exposes_operational_lessons_context_var(self):
        r = self.client.get(reverse('content:dashboard'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('operational_lessons', r.context)
        operational_numbers = sorted(lp['lesson'].number for lp in r.context['operational_lessons'])
        self.assertEqual(operational_numbers, [11, 21])

    def test_operational_lessons_are_never_locked(self):
        """Lessons 11 and 21 must be unlocked even when the user has zero
        course progress. The operational track is post-course material that
        doesn't gate on the certificate."""
        r = self.client.get(reverse('content:dashboard'))
        for lp in r.context['operational_lessons']:
            self.assertFalse(
                lp['is_locked'],
                f'Operational lesson #{lp["lesson"].number} must be unlocked.',
            )

    def test_extras_does_not_include_operational_lessons(self):
        """The legacy extra_lessons context var must NOT contain operational
        lessons — the dashboard renders them in a separate section."""
        r = self.client.get(reverse('content:dashboard'))
        extra_numbers = sorted(lp['lesson'].number for lp in r.context['extra_lessons'])
        self.assertNotIn(11, extra_numbers)
        self.assertNotIn(21, extra_numbers)
        self.assertIn(12, extra_numbers,
                      'Lesson 12 (regular extra) must still be in extra_lessons.')

    def test_operational_lesson_directly_accessible(self):
        """A regular paid user with zero progress can directly open lesson 21
        (operational). The view must NOT redirect to the dashboard."""
        l21 = Lesson.objects.get(number=21)
        r = self.client.get(reverse('content:lesson_detail', kwargs={'slug': l21.slug}))
        self.assertEqual(
            r.status_code, 200,
            'Operational lesson 21 must be directly accessible without completing the course.',
        )

    def test_completing_operational_lessons_does_not_grant_certificate(self):
        """Marking both operational lessons complete (without any course
        progress) must still leave can_get_certificate=False."""
        for i in (11, 21):
            LessonProgress.objects.create(
                user=self.user, lesson=Lesson.objects.get(number=i)
            ).mark_complete()
        r = self.client.get(reverse('content:progress_summary'))
        self.assertFalse(r.context['can_get_certificate'])
        self.assertEqual(r.context['operational_completed_count'], 2)
        self.assertEqual(r.context['completed_count'], 0,
                         'Course completion stat must not include operational lessons.')
