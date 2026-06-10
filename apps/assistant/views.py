from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
import json
import logging

from apps.core.mixins import YoCodeLoginRequiredMixin, PaidUserRequiredMixin
from apps.core.rate_limit import RateLimitMixin
from apps.content.models import Lesson
from .models import ChatSession, ChatMessage, AIAssistantConfig
from .gemini_service import get_gemini_service
from .context_builder import ContextBuilder

logger = logging.getLogger(__name__)


class ChatView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Main chat interface view."""
    
    def get(self, request, session_id=None):
        """Display chat interface."""
        user = request.user
        
        # Check if AI assistant is enabled
        config = AIAssistantConfig.get_config()
        if not config.is_enabled:
            messages.warning(
                request, 
                'El asistente de IA no está disponible en este momento.'
            )
            return redirect('content:dashboard')
        
        # Get or create chat session
        if session_id:
            session = get_object_or_404(
                ChatSession, 
                id=session_id, 
                user=user
            )
        else:
            # Get most recent active session or create new
            session = ChatSession.objects.filter(
                user=user,
                is_active=True
            ).first()
            
            if not session:
                session = ChatSession.objects.create(user=user)
        
        # Get chat history
        chat_messages = session.messages.all().order_by('created_at')
        
        # Get user's sessions for sidebar
        user_sessions = ChatSession.objects.filter(
            user=user
        ).order_by('-updated_at')[:10]
        
        # Check daily limit
        can_send = user.profile.can_use_ai_assistant()
        remaining_messages = max(0, config.daily_message_limit - user.profile.ai_messages_today)
        
        context = {
            'session': session,
            'messages': chat_messages,
            'user_sessions': user_sessions,
            'can_send': can_send,
            'remaining_messages': remaining_messages,
            'daily_limit': config.daily_message_limit,
        }
        
        return render(request, 'assistant/chat.html', context)


class SendMessageView(RateLimitMixin, YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Handle sending messages to AI assistant (rate limited: 15 per minute)."""
    rate_limit_group = 'ai_chat'
    rate_limit_max = 15
    rate_limit_window = 60
    rate_limit_json = True
    
    @method_decorator(csrf_protect)
    def post(self, request):
        """Process user message and get AI response."""
        user = request.user
        
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            session_id = data.get('session_id')
            lesson_id = data.get('lesson_id')  # Optional: current lesson context
            
            if not user_message:
                return JsonResponse({
                    'success': False,
                    'error': 'El mensaje no puede estar vacío.'
                }, status=400)
            
            # Check per-user daily message limit
            if not user.profile.can_use_ai_assistant():
                return JsonResponse({
                    'success': False,
                    'error': 'Has alcanzado tu límite diario de mensajes. Intenta mañana.'
                }, status=429)

            # v3.14: Org-level token budget (per Yocode_agent.md §2.2 item 8).
            # Sum tokens consumed in the last 24h across ALL assistant messages
            # platform-wide; reject if over the configured limit. Only enforced
            # when the limit is positive (0 means unlimited).
            config = AIAssistantConfig.get_config()
            if config.daily_org_token_limit and config.daily_org_token_limit > 0:
                from django.db.models import Sum
                from datetime import timedelta as _td
                window_start = timezone.now() - _td(hours=24)
                tokens_used_24h = ChatMessage.objects.filter(
                    role='assistant',
                    created_at__gte=window_start,
                ).aggregate(total=Sum('tokens_used'))['total'] or 0
                if tokens_used_24h >= config.daily_org_token_limit:
                    logger.warning(
                        'Org-level token budget exceeded: %s/%s in last 24h. Rejecting request from user %s.',
                        tokens_used_24h, config.daily_org_token_limit, user.id,
                    )
                    return JsonResponse({
                        'success': False,
                        'error': 'El asistente está saturado en este momento. Intenta más tarde.'
                    }, status=429)
            
            # Get or create session
            if session_id:
                session = get_object_or_404(
                    ChatSession, 
                    id=session_id, 
                    user=user
                )
            else:
                session = ChatSession.objects.create(user=user)
            
            # Get lesson context if provided
            lesson = None
            if lesson_id:
                lesson = Lesson.objects.filter(id=lesson_id, status='published').first()
                session.lesson = lesson
                session.save()
            
            # Save user message
            user_msg = ChatMessage.objects.create(
                session=session,
                role='user',
                content=user_message,
                lesson_context=lesson
            )
            
            # Build context
            context_builder = ContextBuilder(user)
            context = context_builder.build_full_context(lesson)
            
            # Get chat history for context
            recent_messages = session.messages.exclude(
                id=user_msg.id
            ).order_by('-created_at')[:10]
            
            chat_history = [
                {'role': msg.role, 'content': msg.content}
                for msg in reversed(list(recent_messages))
            ]
            
            # Get AI response
            gemini = get_gemini_service()
            result = gemini.chat(
                user_message=user_message,
                chat_history=chat_history,
                course_context=f"{context['course_context']}\n\n{context['user_progress']}",
                current_lesson=context['current_lesson']
            )
            
            # Save assistant response
            assistant_msg = ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=result['response'],
                tokens_used=result['tokens_used'],
                lesson_context=lesson
            )
            
            # Update session
            session.total_tokens_used += result['tokens_used']
            if not session.title:
                session.generate_title()
            session.save()
            
            # Update user's daily counter
            user.profile.increment_ai_usage()
            
            # Get remaining messages
            config = AIAssistantConfig.get_config()
            remaining = max(0, config.daily_message_limit - user.profile.ai_messages_today)
            
            return JsonResponse({
                'success': True,
                'response': result['response'],
                'session_id': session.id,
                'message_id': assistant_msg.id,
                'remaining_messages': remaining
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Formato de solicitud inválido.'
            }, status=400)
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return JsonResponse({
                'success': False,
                'error': 'Error al procesar tu mensaje. Intenta de nuevo.'
            }, status=500)


class NewSessionView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Create a new chat session."""

    def get(self, request):
        """Create new session and redirect (supports link clicks)."""
        session = ChatSession.objects.create(user=request.user)
        return redirect('assistant:chat', session_id=session.id)

    def post(self, request):
        """Create new session and redirect (supports form submissions)."""
        session = ChatSession.objects.create(user=request.user)
        return redirect('assistant:chat', session_id=session.id)


class ChatHistoryView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """View all chat history."""
    
    def get(self, request):
        """Display chat history."""
        sessions = ChatSession.objects.filter(
            user=request.user
        ).order_by('-updated_at')
        
        context = {
            'sessions': sessions,
        }
        
        return render(request, 'assistant/chat_history.html', context)


class DeleteSessionView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """Delete a chat session."""

    def post(self, request, session_id):
        """Delete session."""
        session = get_object_or_404(
            ChatSession,
            id=session_id,
            user=request.user
        )
        session.delete()

        messages.success(request, 'Conversación eliminada.')
        return redirect('assistant:history')


class DeleteAllSessionsView(YoCodeLoginRequiredMixin, PaidUserRequiredMixin, View):
    """
    v3.14: User-facing "delete all my chat history" feature.

    Required for LFPDPPP / GDPR-style "right to be forgotten" compliance per
    Yocode_agent.md §4 priority 1 item 3. Wipes every ChatSession (and via FK
    cascade every ChatMessage) belonging to the requesting user.

    POST-only. CSRF protected by Django's middleware. The user must confirm via
    the frontend dialog before submitting; the backend trusts the POST as the
    intent confirmation (the user is authenticated to their own account, so
    deleting their own data needs no further authorization step).
    """

    def post(self, request):
        user = request.user
        sessions_qs = ChatSession.objects.filter(user=user)
        count = sessions_qs.count()
        sessions_qs.delete()

        if count > 0:
            logger.info(
                'User-initiated chat history deletion: user=%s, sessions_deleted=%s',
                user.id, count,
            )
            messages.success(
                request,
                f'Tu historial fue eliminado ({count} conversación{"es" if count != 1 else ""}). '
                'No guardamos copia.'
            )
        else:
            messages.info(request, 'No tenías conversaciones que eliminar.')

        return redirect('assistant:history')


class APIStatusView(View):
    """Check Gemini API status (admin only)."""

    def get(self, request):
        """Return API status as JSON."""
        # Only allow superusers/staff
        if not request.user.is_authenticated or not (request.user.is_superuser or request.user.is_staff):
            return JsonResponse({
                'error': 'Unauthorized'
            }, status=403)

        gemini = get_gemini_service()
        status = gemini.check_api_status()

        return JsonResponse(status)
