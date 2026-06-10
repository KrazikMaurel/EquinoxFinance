"""
Tests for Spanish spelling and accent validation across the frontend,
and core utility tests (rate limiting, etc).
"""
import os
import re
import time
from pathlib import Path
from django.test import TestCase, RequestFactory
from django.core.cache import cache
from django.conf import settings
from django.http import HttpResponse
from django.views import View


class RateLimitModuleTest(TestCase):
    """Tests for the core rate_limit module."""

    def setUp(self):
        cache.clear()
        self.factory = RequestFactory()

    def test_is_rate_limited_allows_under_limit(self):
        """Requests under the limit are allowed."""
        from apps.core.rate_limit import is_rate_limited

        request = self.factory.get('/')
        request.META['REMOTE_ADDR'] = '10.0.0.1'

        limited, remaining = is_rate_limited(request, 'test_group', 5, 60)
        self.assertFalse(limited)
        self.assertEqual(remaining, 4)

    def test_is_rate_limited_blocks_over_limit(self):
        """Requests over the limit are blocked."""
        from apps.core.rate_limit import is_rate_limited

        request = self.factory.get('/')
        request.META['REMOTE_ADDR'] = '10.0.0.2'

        # Exhaust the limit
        for _ in range(5):
            is_rate_limited(request, 'test_block', 5, 60)

        limited, remaining = is_rate_limited(request, 'test_block', 5, 60)
        self.assertTrue(limited)
        self.assertEqual(remaining, 0)

    def test_different_groups_are_independent(self):
        """Rate limits for different groups don't interfere."""
        from apps.core.rate_limit import is_rate_limited

        request = self.factory.get('/')
        request.META['REMOTE_ADDR'] = '10.0.0.3'

        # Exhaust group A
        for _ in range(3):
            is_rate_limited(request, 'group_a', 3, 60)

        # Group A is limited
        limited_a, _ = is_rate_limited(request, 'group_a', 3, 60)
        self.assertTrue(limited_a)

        # Group B is not limited
        limited_b, _ = is_rate_limited(request, 'group_b', 3, 60)
        self.assertFalse(limited_b)

    def test_different_ips_are_independent(self):
        """Rate limits for different IPs don't interfere."""
        from apps.core.rate_limit import is_rate_limited

        req1 = self.factory.get('/')
        req1.META['REMOTE_ADDR'] = '10.0.0.10'

        req2 = self.factory.get('/')
        req2.META['REMOTE_ADDR'] = '10.0.0.11'

        # Exhaust IP1
        for _ in range(3):
            is_rate_limited(req1, 'ip_test', 3, 60)
        limited1, _ = is_rate_limited(req1, 'ip_test', 3, 60)
        self.assertTrue(limited1)

        # IP2 is not limited
        limited2, _ = is_rate_limited(req2, 'ip_test', 3, 60)
        self.assertFalse(limited2)

    def test_rate_limit_mixin_returns_429(self):
        """RateLimitMixin returns 429 on POST when limit exceeded."""
        from apps.core.rate_limit import RateLimitMixin

        class TestView(RateLimitMixin, View):
            rate_limit_group = 'mixin_test'
            rate_limit_max = 2
            rate_limit_window = 60

            def post(self, request):
                return HttpResponse('OK')

        view = TestView.as_view()

        request = self.factory.post('/')
        request.META['REMOTE_ADDR'] = '10.0.0.20'

        # First 2 should succeed
        resp1 = view(request)
        self.assertEqual(resp1.status_code, 200)
        resp2 = view(request)
        self.assertEqual(resp2.status_code, 200)

        # Third should be rate limited
        resp3 = view(request)
        self.assertEqual(resp3.status_code, 429)

    def test_rate_limit_mixin_allows_get(self):
        """RateLimitMixin does not rate limit GET requests."""
        from apps.core.rate_limit import RateLimitMixin

        class TestView(RateLimitMixin, View):
            rate_limit_group = 'mixin_get_test'
            rate_limit_max = 1
            rate_limit_window = 60

            def get(self, request):
                return HttpResponse('OK')

        view = TestView.as_view()

        request = self.factory.get('/')
        request.META['REMOTE_ADDR'] = '10.0.0.21'

        # GET requests should never be rate limited
        for _ in range(5):
            resp = view(request)
            self.assertEqual(resp.status_code, 200)

    def test_x_forwarded_for_respected(self):
        """Rate limiter uses X-Forwarded-For header (PythonAnywhere proxy)."""
        from apps.core.rate_limit import _get_client_ip

        request = self.factory.get('/')
        request.META['HTTP_X_FORWARDED_FOR'] = '203.0.113.50, 70.41.3.18'
        request.META['REMOTE_ADDR'] = '127.0.0.1'

        ip = _get_client_ip(request)
        self.assertEqual(ip, '203.0.113.50')





class SpanishAccentTest(TestCase):
    """
    Test that all frontend templates and lesson content use proper Spanish accents.

    Common words that require accents:
    - qué, cómo, cuál, cuándo, dónde, quién (interrogatives)
    - más, después, también, aquí, allí
    - lección, sesión, información, configuración, automatización
    - contraseña, electrónico, código, único
    - fácil, difícil, rápido
    - está, están, será, serán, podrá, etc.
    """

    # Words that should ALWAYS have accents when used in Spanish
    # Format: (incorrect, correct)
    ACCENT_RULES = [
        # Interrogatives and exclamatives (when used as questions/emphasis)
        # Note: These depend on context, so we check specific patterns

        # Common words that always need accents
        (r'\bmas\b(?!\s*tarde)', 'más'),  # "más" (except "mas tarde" which is wrong too)
        (r'\bpagina\b', 'página'),
        (r'\bleccion\b', 'lección'),
        (r'\bsesion\b', 'sesión'),
        (r'\binformacion\b', 'información'),
        (r'\bconfiguracion\b', 'configuración'),
        (r'\bautomatizacion\b', 'automatización'),
        (r'\bintroduccion\b', 'introducción'),
        (r'\bdepuracion\b', 'depuración'),
        (r'\bexplicacion\b', 'explicación'),
        (r'\bdefinicion\b', 'definición'),
        (r'\brevision\b', 'revisión'),
        (r'\bdescripcion\b', 'descripción'),
        (r'\bsolucion\b', 'solución'),
        (r'\bdevolucion\b', 'devolución'),
        (r'\bpuntuacion\b', 'puntuación'),
        (r'\bevaluacion\b', 'evaluación'),
        (r'\bcontrasena\b', 'contraseña'),
        (r'\belectronico\b', 'electrónico'),
        (r'\bcodigo\b', 'código'),
        (r'\bunico\b', 'único'),
        (r'\bfacil\b', 'fácil'),
        (r'\bdificil\b', 'difícil'),
        (r'\brapido\b', 'rápido'),
        (r'\brapidos\b', 'rápidos'),
        (r'\bgarantia\b', 'garantía'),
        (r'\bdia\b(?!grama|logo)', 'día'),  # "día" but not "diagrama" or "dialogo"
        (r'\bdias\b', 'días'),
        (r'\bestan\b', 'están'),
        (r'\btambien\b', 'también'),
        (r'\baqui\b', 'aquí'),
        (r'\balli\b', 'allí'),
        (r'\basi\b', 'así'),
        (r'\bminimo\b', 'mínimo'),
        (r'\bmaximo\b', 'máximo'),
        (r'\bmetodo\b', 'método'),
        (r'\bnumero\b', 'número'),
        (r'\bnumeros\b', 'números'),
        (r'\btecnica\b', 'técnica'),
        (r'\btecnico\b', 'técnico'),
        (r'\bpractico\b', 'práctico'),
        (r'\bpractica\b', 'práctica'),
        (r'\bpracticas\b', 'prácticas'),
        (r'\bpracticos\b', 'prácticos'),
        (r'\bstatisticas\b', 'estadísticas'),
        (r'\bestadisticas\b', 'estadísticas'),
        (r'\btitulo\b', 'título'),
        (r'\bcapitulo\b', 'capítulo'),
        (r'\barticulo\b', 'artículo'),
        (r'\barticulos\b', 'artículos'),
        (r'\bexito\b', 'éxito'),
        # Note: "exitoso" doesn't need an accent
        (r'\bultimo\b', 'último'),
        (r'\bultima\b', 'última'),
        (r'\bproximo\b', 'próximo'),
        (r'\bproxima\b', 'próxima'),
        (r'\bvalido\b', 'válido'),
        (r'\binvalido\b', 'inválido'),
        (r'\bbasico\b', 'básico'),
        (r'\bbasicos\b', 'básicos'),
        (r'\bdisenado\b', 'diseñado'),
        (r'\bensena\b', 'enseña'),
        (r'\bensenamos\b', 'enseñamos'),
        (r'\bano\b(?!t)', 'año'),  # "año" but not "anot..." (anotación)
        (r'\banos\b', 'años'),
        (r'\bdueno\b', 'dueño'),
        (r'\bespanol\b', 'español'),
        (r'\blatinoamerica\b', 'latinoamérica'),
        (r'\bresena\b', 'reseña'),
        (r'\bresenas\b', 'reseñas'),
        (r'\bsatisfaccion\b', 'satisfacción'),
        (r'\bcaracteristicas\b', 'características'),
        (r'\bcaracteristica\b', 'característica'),
        (r'\bautomatico\b', 'automático'),
        (r'\bautomaticos\b', 'automáticos'),
        (r'\bautomaticamente\b', 'automáticamente'),
        (r'\betico\b', 'ético'),
        (r'\bteoria\b', 'teoría'),
        (r'\bprecision\b', 'precisión'),
        (r'\brecibiras\b', 'recibirás'),
        (r'\bseras\b', 'serás'),
        (r'\bestara\b', 'estará'),
        (r'\bpodras\b', 'podrás'),
        (r'\bsabras\b', 'sabrás'),
        (r'\bveras\b', 'verás'),
        (r'\btendras\b', 'tendrás'),
        (r'\bharas\b', 'harás'),
        (r'\bdescubriras\b', 'descubrirás'),
        (r'\baprenderas\b', 'aprenderás'),
        # Note: 'continua' as adjective (e.g., "formación continua") doesn't need accent
        # Only the verb form "continúa" (he/she continues, or imperative) needs accent
        # Excluding this pattern as it causes false positives with adjective form
        # Note: 'continue' is excluded because it matches Python keyword in code examples
        (r'\blogre\b', 'logré'),
        (r'\bdesarrolle\b', 'desarrollé'),
        (r'\bimpresionaran\b', 'impresionarán'),
        (r'\bayudo\b', 'ayudó'),
        (r'\bsalio\b', 'salió'),
        (r'\bregistrate\b', 'regístrate'),
        (r'\bunete\b', 'únete'),
        (r'\bobtien\b', 'obtén'),
        (r'\bharia\b', 'haría'),
        (r'\bpiensalo\b', 'piénsalo'),
    ]

    # Question patterns that need accents
    QUESTION_PATTERNS = [
        (r'\bque\s+es\b', 'qué es'),
        (r'\bque\s+son\b', 'qué son'),
        (r'\bque\s+sigue\b', 'qué sigue'),
        (r'\bcomo\s+funciona\b', 'cómo funciona'),
        (r'\bcomo\s+funcionan\b', 'cómo funcionan'),
        (r'\bcomo\s+instalo\b', 'cómo instalo'),
        (r'\bcomo\s+usar\b', 'cómo usar'),
        (r'\bpor\s+que\b', 'por qué'),  # When asking "why"
    ]

    # Files/directories to exclude from checking
    EXCLUDE_PATTERNS = [
        'staticfiles/',
        'static/',
        '__pycache__',
        '.git',
        'migrations/',
        'node_modules/',
        'venv/',
        '.env',
    ]

    def setUp(self):
        self.base_dir = settings.BASE_DIR
        self.errors = []

    def _should_check_file(self, filepath):
        """Check if file should be validated."""
        filepath_str = str(filepath)
        for pattern in self.EXCLUDE_PATTERNS:
            if pattern in filepath_str:
                return False
        return True

    def _check_content(self, content, filepath):
        """Check content for missing accents and return list of issues."""
        issues = []

        # Convert to lowercase for checking
        content_lower = content.lower()

        for pattern, correct in self.ACCENT_RULES:
            matches = list(re.finditer(pattern, content_lower, re.IGNORECASE))
            for match in matches:
                # Get context around the match
                start = max(0, match.start() - 20)
                end = min(len(content), match.end() + 20)
                context = content[start:end].replace('\n', ' ')
                issues.append({
                    'file': filepath,
                    'word': match.group(),
                    'correct': correct,
                    'context': f'...{context}...'
                })

        return issues

    def test_templates_have_correct_spanish_accents(self):
        """Test that all HTML templates use correct Spanish accents."""
        templates_dir = self.base_dir / 'templates'
        apps_dir = self.base_dir / 'apps'

        all_issues = []

        # Check global templates
        if templates_dir.exists():
            for html_file in templates_dir.rglob('*.html'):
                if self._should_check_file(html_file):
                    content = html_file.read_text(encoding='utf-8')
                    issues = self._check_content(content, html_file)
                    all_issues.extend(issues)

        # Check app templates
        if apps_dir.exists():
            for html_file in apps_dir.rglob('*.html'):
                if self._should_check_file(html_file):
                    content = html_file.read_text(encoding='utf-8')
                    issues = self._check_content(content, html_file)
                    all_issues.extend(issues)

        if all_issues:
            error_msg = f"\n\nFound {len(all_issues)} Spanish accent issues in templates:\n"
            for issue in all_issues[:20]:  # Show first 20
                error_msg += f"\n  - {issue['file'].name}: '{issue['word']}' should be '{issue['correct']}'"
                error_msg += f"\n    Context: {issue['context']}"
            if len(all_issues) > 20:
                error_msg += f"\n  ... and {len(all_issues) - 20} more issues"
            self.fail(error_msg)

    def test_python_files_have_correct_spanish_in_strings(self):
        """Test that Python files with Spanish strings use correct accents."""
        apps_dir = self.base_dir / 'apps'

        all_issues = []

        if apps_dir.exists():
            for py_file in apps_dir.rglob('*.py'):
                if self._should_check_file(py_file) and 'tests' not in str(py_file):
                    # Only check string literals in Python files
                    content = py_file.read_text(encoding='utf-8')

                    # Extract strings from Python code (simplified)
                    # Look for content inside quotes that contains Spanish
                    string_matches = re.findall(r'["\']([^"\']*(?:cion|eno|ano|dia|mas|como)[^"\']*)["\']', content, re.IGNORECASE)
                    for string_content in string_matches:
                        issues = self._check_content(string_content, py_file)
                        all_issues.extend(issues)

        # This test is informational - don't fail, just warn
        if all_issues:
            import warnings
            warnings.warn(f"Found {len(all_issues)} potential Spanish accent issues in Python strings")


class SpanishGrammarTest(TestCase):
    """
    Test for common Spanish grammar issues beyond accents.
    """

    def test_opening_punctuation_marks(self):
        """Test that Spanish uses opening punctuation marks (¿ and ¡)."""
        templates_dir = settings.BASE_DIR / 'templates'
        apps_dir = settings.BASE_DIR / 'apps'

        issues = []

        # Pattern: Question without opening ¿
        question_pattern = re.compile(r'(?<![¿])[A-ZÁÉÍÓÚÜÑ][^.!?]*\?')

        for directory in [templates_dir, apps_dir]:
            if directory.exists():
                for html_file in directory.rglob('*.html'):
                    if 'staticfiles' not in str(html_file):
                        content = html_file.read_text(encoding='utf-8')
                        # Remove HTML tags for cleaner checking
                        text = re.sub(r'<[^>]+>', ' ', content)

                        matches = question_pattern.findall(text)
                        for match in matches:
                            # Filter out false positives (like URLs, code, etc.)
                            if len(match) > 10 and not any(x in match for x in ['http', '{%', '{{', '//']):
                                issues.append({
                                    'file': html_file.name,
                                    'text': match[:50] + '...' if len(match) > 50 else match
                                })

        # This is informational - many questions might be in specific contexts
        if issues:
            import warnings
            warnings.warn(f"Found {len(issues)} potential missing opening question marks (¿)")
