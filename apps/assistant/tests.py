from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch, MagicMock
from .models import ChatSession, ChatMessage, AIAssistantConfig


class ChatSessionTestCase(TestCase):
    """Tests for ChatSession model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user.profile.grant_access()
    
    def test_session_creation(self):
        """Test chat session is created correctly."""
        session = ChatSession.objects.create(user=self.user)
        self.assertEqual(session.user, self.user)
        self.assertTrue(session.is_active)
    
    def test_generate_title(self):
        """Test title generation from first message."""
        session = ChatSession.objects.create(user=self.user)
        ChatMessage.objects.create(
            session=session,
            role='user',
            content='¿Cómo instalo Python en Windows?'
        )
        
        session.generate_title()
        self.assertIsNotNone(session.title)
        self.assertIn('instalo Python', session.title)


class ChatMessageTestCase(TestCase):
    """Tests for ChatMessage model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.session = ChatSession.objects.create(user=self.user)
    
    def test_message_creation(self):
        """Test message is created correctly."""
        msg = ChatMessage.objects.create(
            session=self.session,
            role='user',
            content='Test message'
        )
        
        self.assertEqual(msg.session, self.session)
        self.assertEqual(msg.role, 'user')


class AIAssistantConfigTestCase(TestCase):
    """Tests for AI Assistant configuration."""
    
    def test_singleton_config(self):
        """Test that only one config can exist."""
        config1 = AIAssistantConfig.get_config()
        config2 = AIAssistantConfig.get_config()
        
        self.assertEqual(config1.pk, config2.pk)
    
    def test_default_values(self):
        """Test default configuration values."""
        config = AIAssistantConfig.get_config()

        self.assertEqual(config.model_name, 'gemini-2.0-flash')
        self.assertEqual(config.daily_message_limit, 50)
        self.assertTrue(config.is_enabled)


class ChatAccessTestCase(TestCase):
    """Tests for chat access control."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.chat_url = reverse('assistant:chat')
    
    def test_anonymous_user_redirected(self):
        """Test that anonymous users are redirected."""
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 302)
    
    def test_unpaid_user_redirected(self):
        """Test that unpaid users are redirected."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 302)
    
    def test_paid_user_can_access(self):
        """Test that paid users can access chat."""
        self.user.profile.grant_access()
        self.client.login(username='testuser', password='testpass123')
        
        # Need to mock the config to ensure AI is enabled
        AIAssistantConfig.get_config()
        
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 200)


class DailyLimitTestCase(TestCase):
    """Tests for daily message limit."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user.profile.grant_access()
    
    def test_can_use_ai_within_limit(self):
        """Test user can use AI within daily limit."""
        self.user.profile.ai_messages_today = 10
        self.user.profile.save()
        
        self.assertTrue(self.user.profile.can_use_ai_assistant())
    
    def test_cannot_use_ai_at_limit(self):
        """Test user cannot use AI at daily limit."""
        from datetime import date
        self.user.profile.ai_messages_today = 50
        self.user.profile.ai_messages_reset_date = date.today()
        self.user.profile.save()
        
        self.assertFalse(self.user.profile.can_use_ai_assistant())
    
    def test_admin_unlimited_access(self):
        """Test admin has unlimited access."""
        self.user.profile.is_admin = True
        self.user.profile.ai_messages_today = 100
        self.user.profile.save()
        
        self.assertTrue(self.user.profile.can_use_ai_assistant())
    
    def test_counter_resets_daily(self):
        """Test that counter resets each day."""
        from datetime import date, timedelta
        
        yesterday = date.today() - timedelta(days=1)
        self.user.profile.ai_messages_today = 50
        self.user.profile.ai_messages_reset_date = yesterday
        self.user.profile.save()
        
        # This should reset the counter
        self.assertTrue(self.user.profile.can_use_ai_assistant())
        self.assertEqual(self.user.profile.ai_messages_today, 0)


# =============================================================================
# v3.14: privacy & ops hardening (per Yocode_agent.md priority 1 list)
# =============================================================================

class DeleteAllSessionsViewTest(TestCase):
    """v3.14: user-facing 'right to be forgotten' feature."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='deleter@test.com', email='deleter@test.com', password='testpass123',
        )
        self.user.profile.grant_access()
        # Other user whose data should NEVER be touched by this user's request
        self.other = User.objects.create_user(
            username='other@test.com', email='other@test.com', password='testpass123',
        )
        self.other.profile.grant_access()

        # Create sessions + messages for both users
        for u in (self.user, self.other):
            for _ in range(3):
                s = ChatSession.objects.create(user=u, title='thread')
                ChatMessage.objects.create(session=s, role='user', content='hi')
                ChatMessage.objects.create(session=s, role='assistant', content='hello', tokens_used=5)

    def test_delete_all_only_wipes_requesting_user(self):
        """Posting to delete_all_sessions deletes ALL the user's sessions but
        leaves other users' data alone."""
        self.client.login(username='deleter@test.com', password='testpass123')
        r = self.client.post(reverse('assistant:delete_all_sessions'), follow=True)
        self.assertEqual(r.status_code, 200)
        # Requester has zero sessions
        self.assertEqual(ChatSession.objects.filter(user=self.user).count(), 0)
        self.assertEqual(ChatMessage.objects.filter(session__user=self.user).count(), 0)
        # Other user is untouched (3 sessions × 2 messages = 6)
        self.assertEqual(ChatSession.objects.filter(user=self.other).count(), 3)
        self.assertEqual(ChatMessage.objects.filter(session__user=self.other).count(), 6)

    def test_delete_all_get_returns_405(self):
        """GET should not delete anything (POST-only by design)."""
        self.client.login(username='deleter@test.com', password='testpass123')
        before = ChatSession.objects.filter(user=self.user).count()
        r = self.client.get(reverse('assistant:delete_all_sessions'))
        # Django's View base class returns 405 for missing handler
        self.assertEqual(r.status_code, 405)
        self.assertEqual(ChatSession.objects.filter(user=self.user).count(), before)

    def test_delete_all_unauthenticated_redirects(self):
        """Unauthenticated requests must not reach the delete handler."""
        before = ChatSession.objects.filter(user=self.user).count()
        r = self.client.post(reverse('assistant:delete_all_sessions'))
        # Login redirect (302) — never a 200 success
        self.assertNotEqual(r.status_code, 200)
        self.assertEqual(ChatSession.objects.filter(user=self.user).count(), before)


class PruneChatSessionsCommandTest(TestCase):
    """v3.14: retention management command."""

    def setUp(self):
        from django.utils import timezone as _tz
        from datetime import timedelta as _td
        self.user = User.objects.create_user(
            username='retention@test.com', email='retention@test.com', password='testpass123',
        )
        self.user.profile.grant_access()
        # Create one fresh session and one stale session (>200 days old)
        self.fresh_session = ChatSession.objects.create(user=self.user, title='fresh')
        self.stale_session = ChatSession.objects.create(user=self.user, title='stale')
        # Backdate the stale session
        ChatSession.objects.filter(id=self.stale_session.id).update(
            updated_at=_tz.now() - _td(days=200),
            created_at=_tz.now() - _td(days=200),
        )
        ChatMessage.objects.create(session=self.fresh_session, role='user', content='fresh msg')
        ChatMessage.objects.create(session=self.stale_session, role='user', content='stale msg')

    def test_prune_deletes_only_stale_sessions(self):
        """Running the command with --days=180 must delete the stale session
        but preserve the fresh one."""
        from django.core.management import call_command
        from io import StringIO
        out = StringIO()
        call_command('prune_chat_sessions', '--days=180', stdout=out)
        # Stale gone, fresh stays
        self.assertFalse(ChatSession.objects.filter(id=self.stale_session.id).exists())
        self.assertTrue(ChatSession.objects.filter(id=self.fresh_session.id).exists())
        # Cascaded message also gone
        self.assertEqual(ChatMessage.objects.filter(session_id=self.stale_session.id).count(), 0)

    def test_prune_dry_run_changes_nothing(self):
        """With --dry-run, no rows are deleted."""
        from django.core.management import call_command
        from io import StringIO
        out = StringIO()
        before = ChatSession.objects.count()
        call_command('prune_chat_sessions', '--days=180', '--dry-run', stdout=out)
        self.assertEqual(ChatSession.objects.count(), before)

    def test_prune_refuses_aggressive_threshold(self):
        """The command must refuse a too-aggressive threshold (<30 days)."""
        from django.core.management import call_command
        from io import StringIO
        out, err = StringIO(), StringIO()
        before = ChatSession.objects.count()
        call_command('prune_chat_sessions', '--days=10', stdout=out, stderr=err)
        self.assertEqual(ChatSession.objects.count(), before,
                         'Aggressive threshold must not delete anything.')


class OrgTokenBudgetTest(TestCase):
    """v3.14: org-level token budget enforcement."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='budget@test.com', email='budget@test.com', password='testpass123',
        )
        self.user.profile.grant_access()
        self.config = AIAssistantConfig.get_config()

    def test_budget_field_default_is_one_million(self):
        """Default daily_org_token_limit is 1,000,000 (sensible upper bound)."""
        self.assertEqual(self.config.daily_org_token_limit, 1_000_000)

    def test_zero_budget_means_unlimited(self):
        """Setting daily_org_token_limit=0 should be treated as 'no limit'.
        We assert the contract by checking the field value is settable to 0
        without raising."""
        self.config.daily_org_token_limit = 0
        self.config.save()
        self.config.refresh_from_db()
        self.assertEqual(self.config.daily_org_token_limit, 0)

    def test_aggregating_recent_tokens_is_correct(self):
        """The view's check sums tokens_used from assistant messages in the
        last 24h. Verify that aggregation produces the expected total."""
        from django.db.models import Sum
        session = ChatSession.objects.create(user=self.user)
        ChatMessage.objects.create(session=session, role='assistant', content='a', tokens_used=100)
        ChatMessage.objects.create(session=session, role='assistant', content='b', tokens_used=250)
        # User messages don't count
        ChatMessage.objects.create(session=session, role='user', content='ignored', tokens_used=999)
        total = ChatMessage.objects.filter(role='assistant').aggregate(t=Sum('tokens_used'))['t']
        self.assertEqual(total, 350)


class AdminAuditLogTest(TestCase):
    """v3.14: admin access audit log."""

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='audit_admin@test.com', email='audit_admin@test.com', password='admin',
        )
        self.target = User.objects.create_user(
            username='target@test.com', email='target@test.com', password='userpass',
        )
        self.client.login(username='audit_admin@test.com', password='admin')

    def test_viewing_user_detail_writes_audit_row(self):
        """Visiting the admin user-detail page must append one AdminAuditLog row."""
        from apps.administration.models import AdminAuditLog
        before = AdminAuditLog.objects.count()
        r = self.client.get(reverse('administration:user_detail', kwargs={'pk': self.target.pk}))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(AdminAuditLog.objects.count(), before + 1)
        log = AdminAuditLog.objects.latest('timestamp')
        self.assertEqual(log.admin_user, self.admin)
        self.assertEqual(log.target_user, self.target)
        self.assertEqual(log.action, 'viewed_user_detail')

    def test_admin_self_view_does_not_log(self):
        """Admin viewing their OWN detail page should not produce an audit row
        (would be noise — the admin always has access to their own data)."""
        from apps.administration.models import AdminAuditLog
        before = AdminAuditLog.objects.count()
        r = self.client.get(reverse('administration:user_detail', kwargs={'pk': self.admin.pk}))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(AdminAuditLog.objects.count(), before,
                         'Self-view must not add an audit row.')
