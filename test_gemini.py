#!/usr/bin/env python
"""
Quick script to test Gemini API connection.
Run with: python test_gemini.py
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yocode.settings')
django.setup()

from apps.assistant.gemini_service import reset_gemini_service, get_gemini_service

def test_gemini():
    print("=" * 50)
    print("GEMINI API CONNECTION TEST")
    print("=" * 50)

    # Reset to pick up any config changes
    reset_gemini_service()
    gemini = get_gemini_service()

    if not gemini.client:
        print("\n[ERROR] Gemini client not initialized")
        print("   Check that GEMINI_API_KEY is set in .env")
        return False

    print("\n[OK] Gemini client initialized")
    print(f"  Model: {gemini.config.model_name if gemini.config else 'gemini-2.0-flash'}")

    print("\nSending test message...")
    result = gemini.chat(
        user_message="Responde solo con: OK",
        chat_history=[],
        course_context="Test",
        current_lesson="Test"
    )

    if result['success']:
        print("\n[SUCCESS] API is working correctly!")
        print(f"   Response: {result['response'][:100]}")
        print(f"   Tokens used: {result['tokens_used']}")
        return True
    else:
        print(f"\n[FAILED] {result['response']}")
        print("\nPossible solutions:")
        print("  1. Enable billing at https://console.cloud.google.com/billing")
        print("  2. Wait for rate limit reset (usually 1 minute or daily)")
        print("  3. Create new API key with billing enabled")
        return False

if __name__ == "__main__":
    success = test_gemini()
    print("\n" + "=" * 50)
    sys.exit(0 if success else 1)
