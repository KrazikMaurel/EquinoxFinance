"""
Simple rate limiting using Django's cache framework.
No external dependencies required — works with any Django cache backend.
"""
import time
import hashlib
import logging
from functools import wraps

from django.core.cache import cache
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render

logger = logging.getLogger(__name__)


def _get_client_ip(request):
    """Extract client IP, accounting for proxies (PythonAnywhere)."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def _make_cache_key(group, identifier):
    """Create a safe cache key."""
    raw = f"ratelimit:{group}:{identifier}"
    return hashlib.md5(raw.encode()).hexdigest()


def is_rate_limited(request, group, max_requests, window_seconds):
    """Check if a request should be rate limited.

    Args:
        request: Django HttpRequest
        group: String identifier for the rate limit group (e.g. 'login', 'register')
        max_requests: Maximum number of requests allowed in the window
        window_seconds: Time window in seconds

    Returns:
        (is_limited: bool, remaining: int)
    """
    ip = _get_client_ip(request)
    cache_key = _make_cache_key(group, ip)

    # Get existing request timestamps
    request_log = cache.get(cache_key, [])
    now = time.time()

    # Filter out expired timestamps
    request_log = [t for t in request_log if now - t < window_seconds]

    if len(request_log) >= max_requests:
        return True, 0

    # Add current request
    request_log.append(now)
    cache.set(cache_key, request_log, window_seconds)

    remaining = max_requests - len(request_log)
    return False, remaining


def rate_limit(group, max_requests, window_seconds, json_response=False):
    """Decorator for rate limiting views.

    Args:
        group: Rate limit group name (e.g. 'login', 'register')
        max_requests: Max requests per window
        window_seconds: Window size in seconds
        json_response: If True, return JSON 429; otherwise render HTML error
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            limited, remaining = is_rate_limited(
                request, group, max_requests, window_seconds
            )
            if limited:
                ip = _get_client_ip(request)
                logger.warning(
                    f"Rate limit exceeded: group={group} ip={ip} "
                    f"limit={max_requests}/{window_seconds}s"
                )
                if json_response:
                    return JsonResponse(
                        {'error': 'Demasiadas solicitudes. Intenta de nuevo en unos minutos.'},
                        status=429
                    )
                return HttpResponse(
                    'Demasiadas solicitudes. Intenta de nuevo en unos minutos.',
                    status=429
                )
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


class RateLimitMixin:
    """Mixin for class-based views with rate limiting.

    Usage:
        class MyView(RateLimitMixin, View):
            rate_limit_group = 'my_endpoint'
            rate_limit_max = 10
            rate_limit_window = 60  # seconds
            rate_limit_json = False  # HTML response on limit
    """
    rate_limit_group = 'default'
    rate_limit_max = 30
    rate_limit_window = 60
    rate_limit_json = False

    def dispatch(self, request, *args, **kwargs):
        # Only rate-limit POST requests (GET is idempotent)
        if request.method == 'POST':
            limited, remaining = is_rate_limited(
                request,
                self.rate_limit_group,
                self.rate_limit_max,
                self.rate_limit_window
            )
            if limited:
                ip = _get_client_ip(request)
                logger.warning(
                    f"Rate limit exceeded: group={self.rate_limit_group} ip={ip} "
                    f"limit={self.rate_limit_max}/{self.rate_limit_window}s"
                )
                if self.rate_limit_json:
                    return JsonResponse(
                        {'error': 'Demasiadas solicitudes. Intenta de nuevo en unos minutos.'},
                        status=429
                    )
                return HttpResponse(
                    'Demasiadas solicitudes. Intenta de nuevo en unos minutos.',
                    status=429
                )
        return super().dispatch(request, *args, **kwargs)
