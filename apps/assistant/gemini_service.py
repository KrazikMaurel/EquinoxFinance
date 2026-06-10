"""
Google Gemini AI Integration Service

This module handles all interactions with the Google Gemini API.
It provides a simple interface for the chat functionality.

SETUP REQUIREMENTS:
1. Get API key from: https://aistudio.google.com/app/apikey
2. Add to .env: GEMINI_API_KEY=your_api_key_here
3. Install: pip install google-genai
"""

from google import genai
from google.genai import types
from django.conf import settings
from typing import List, Dict, Optional
import logging
import time
import random

logger = logging.getLogger(__name__)

# Retry configuration
MAX_RETRIES = 3
INITIAL_BACKOFF = 1  # seconds
MAX_BACKOFF = 30  # seconds


class GeminiService:
    """Service class for Google Gemini AI interactions."""

    def __init__(self):
        """Initialize Gemini with API key."""
        self.api_key = getattr(settings, 'GEMINI_API_KEY', None)

        if not self.api_key:
            logger.warning(
                "GEMINI_API_KEY not configured. AI Assistant will be disabled. "
                "Get your API key from https://aistudio.google.com/app/apikey"
            )
            self.client = None
            self.config = None
            return

        # Initialize the client
        self.client = genai.Client(api_key=self.api_key)

        # Get config from database
        from .models import AIAssistantConfig
        self.config = AIAssistantConfig.get_config()

    def build_system_prompt(
        self,
        course_context: str = "",
        current_lesson: str = ""
    ) -> str:
        """Build the system prompt with context."""
        if not self.config:
            return ""
        prompt = self.config.system_prompt
        prompt = prompt.replace('{course_context}', course_context or 'No disponible')
        prompt = prompt.replace('{current_lesson}', current_lesson or 'No especificada')
        return prompt

    def format_chat_history(
        self,
        messages: List[Dict[str, str]]
    ) -> List[types.Content]:
        """
        Format chat history for Gemini API.

        Args:
            messages: List of {'role': 'user'|'assistant', 'content': str}

        Returns:
            Formatted messages for Gemini
        """
        formatted = []
        for msg in messages:
            role = 'user' if msg['role'] == 'user' else 'model'
            formatted.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=msg['content'])]
                )
            )
        return formatted

    def chat(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        course_context: str = "",
        current_lesson: str = ""
    ) -> Dict:
        """
        Send a message and get a response.

        Args:
            user_message: The user's message
            chat_history: Previous messages in the conversation
            course_context: Summary of course content for context
            current_lesson: Current lesson the user is viewing

        Returns:
            Dict with 'response', 'tokens_used', 'success'
        """
        if not self.client:
            return {
                'response': "El asistente de IA no está configurado. Por favor contacta al administrador.",
                'tokens_used': 0,
                'success': False
            }

        # Build system prompt
        system_prompt = self.build_system_prompt(course_context, current_lesson)

        # Build conversation history
        contents = []

        # Add system context as first exchange
        contents.append(
            types.Content(
                role='user',
                parts=[types.Part(text=f"[CONTEXTO DEL SISTEMA]\n{system_prompt}\n\n[FIN DEL CONTEXTO]")]
            )
        )
        contents.append(
            types.Content(
                role='model',
                parts=[types.Part(text="Entendido. Soy Equinox Finance IA, tu asistente de aprendizaje. ¿En qué puedo ayudarte hoy?")]
            )
        )

        # Add chat history
        if chat_history:
            contents.extend(self.format_chat_history(chat_history))

        # Add current user message
        contents.append(
            types.Content(
                role='user',
                parts=[types.Part(text=user_message)]
            )
        )

        # Configure generation settings
        generation_config = types.GenerateContentConfig(
            temperature=self.config.temperature if self.config else 0.7,
            max_output_tokens=self.config.max_output_tokens if self.config else 1024,
            top_p=0.95,
            top_k=40,
        )

        # Get model name
        model_name = self.config.model_name if self.config else 'gemini-2.0-flash'

        # Retry loop with exponential backoff for rate limit errors
        last_error = None
        for attempt in range(MAX_RETRIES):
            try:
                # Send request and get response
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=generation_config
                )

                # Extract response text
                response_text = response.text

                # Get token usage if available
                tokens_used = 0
                if hasattr(response, 'usage_metadata') and response.usage_metadata:
                    tokens_used = getattr(response.usage_metadata, 'total_token_count', 0)
                else:
                    # Estimate tokens: 1 token ≈ 4 characters
                    tokens_used = (len(user_message) + len(response_text)) // 4

                logger.info(f"Gemini response generated. Tokens: {tokens_used}")

                return {
                    'response': response_text,
                    'tokens_used': tokens_used,
                    'success': True
                }

            except Exception as e:
                error_str = str(e).lower()
                last_error = e
                logger.error(f"Gemini API error (attempt {attempt + 1}/{MAX_RETRIES}): {str(e)}")

                # Check if it's a retryable rate limit error
                is_rate_limit = '429' in error_str or 'resource_exhausted' in error_str or 'rate' in error_str

                if is_rate_limit and attempt < MAX_RETRIES - 1:
                    # Calculate backoff with jitter
                    backoff = min(INITIAL_BACKOFF * (2 ** attempt) + random.uniform(0, 1), MAX_BACKOFF)
                    logger.warning(f"Rate limit hit, retrying in {backoff:.1f}s...")
                    time.sleep(backoff)
                    continue
                else:
                    # Non-retryable error or max retries reached
                    break

        # All retries failed
        logger.error(f"Gemini API failed after {MAX_RETRIES} attempts")
        return {
            'response': self._get_error_message(last_error),
            'tokens_used': 0,
            'success': False
        }

    def _get_error_message(self, error: Exception) -> str:
        """Get user-friendly error message in Spanish."""
        error_str = str(error).lower()

        if 'quota' in error_str or 'rate' in error_str or 'resource_exhausted' in error_str or '429' in error_str:
            return (
                "El asistente de IA ha alcanzado su límite temporal de uso. "
                "Por favor espera unos minutos e intenta de nuevo. "
                "Si el problema persiste por más de una hora, contacta al soporte."
            )
        elif 'api_key' in error_str or 'authentication' in error_str or 'invalid' in error_str:
            return (
                "Error de configuración del asistente. "
                "Por favor contacta al soporte técnico."
            )
        elif 'safety' in error_str or 'blocked' in error_str:
            return (
                "No puedo responder a esa pregunta. "
                "¿Puedo ayudarte con algo relacionado al curso?"
            )
        else:
            return (
                "Ocurrió un error al procesar tu mensaje. "
                "Por favor intenta de nuevo."
            )

    def check_api_status(self) -> Dict:
        """
        Check if the Gemini API is properly configured and accessible.
        Useful for diagnostics.
        """
        if not self.api_key:
            return {
                'status': 'error',
                'message': 'GEMINI_API_KEY not configured',
                'configured': False
            }

        if not self.client:
            return {
                'status': 'error',
                'message': 'Gemini client not initialized',
                'configured': False
            }

        try:
            # Try a minimal API call to verify connectivity
            model_name = self.config.model_name if self.config else 'gemini-2.0-flash'
            response = self.client.models.generate_content(
                model=model_name,
                contents=[types.Content(
                    role='user',
                    parts=[types.Part(text='Responde solo: OK')]
                )],
                config=types.GenerateContentConfig(max_output_tokens=10)
            )
            return {
                'status': 'ok',
                'message': 'API is working correctly',
                'configured': True,
                'model': model_name
            }
        except Exception as e:
            error_str = str(e).lower()
            if '429' in error_str or 'quota' in error_str or 'resource_exhausted' in error_str:
                return {
                    'status': 'quota_exceeded',
                    'message': 'API quota exceeded - wait or enable billing',
                    'configured': True,
                    'error': str(e)
                }
            elif 'api_key' in error_str or 'authentication' in error_str:
                return {
                    'status': 'auth_error',
                    'message': 'Invalid API key',
                    'configured': True,
                    'error': str(e)
                }
            else:
                return {
                    'status': 'error',
                    'message': 'API error',
                    'configured': True,
                    'error': str(e)
                }


# Singleton instance
_gemini_service = None

def get_gemini_service() -> GeminiService:
    """Get or create Gemini service singleton."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service


def reset_gemini_service():
    """Reset the singleton (useful for testing or config changes)."""
    global _gemini_service
    _gemini_service = None
