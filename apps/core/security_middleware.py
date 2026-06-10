"""
Security middleware for YoCode.
Adds Content-Security-Policy and other security headers.
"""


class ContentSecurityPolicyMiddleware:
    """Add Content-Security-Policy header to all responses.

    Policy is designed for YoCode's specific needs:
    - Tailwind CSS via CDN (cdn.tailwindcss.com)
    - Stripe.js for payments (js.stripe.com)
    - Inline styles (required by Tailwind)
    - Self-hosted static files via WhiteNoise
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Skip CSP for Django admin (it uses lots of inline scripts/styles)
        if request.path.startswith('/yc-gestion-interna/'):
            return response

        csp_directives = [
            # Only allow resources from our domain by default
            "default-src 'self'",

            # Scripts: self + Tailwind CDN + Stripe.js + inline for Tailwind config
            "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com https://js.stripe.com",

            # Styles: self + unsafe-inline (required by Tailwind's runtime styles)
            "style-src 'self' 'unsafe-inline'",

            # Images: self + data URIs (for inline SVGs/icons) + Stripe
            "img-src 'self' data: https://*.stripe.com",

            # Fonts: self only
            "font-src 'self'",

            # Connections: self + Stripe API + Gemini AI API
            "connect-src 'self' https://api.stripe.com https://generativelanguage.googleapis.com",

            # Frames: Stripe uses iframes for 3D Secure
            "frame-src https://js.stripe.com https://hooks.stripe.com",

            # Forms can only submit to our own domain
            "form-action 'self'",

            # Base URI restricted to self (prevents base tag injection)
            "base-uri 'self'",

            # Block all object/embed/applet
            "object-src 'none'",
        ]

        response['Content-Security-Policy'] = '; '.join(csp_directives)

        return response
