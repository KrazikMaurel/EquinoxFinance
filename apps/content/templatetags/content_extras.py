"""Custom template tags and filters for content app."""
import re
from django import template

register = template.Library()


@register.filter
def video_embed_url(url):
    """
    Convert YouTube or Vimeo URLs to embed format.

    Supports:
    - YouTube: youtube.com/watch?v=ID, youtu.be/ID, youtube.com/embed/ID
    - Vimeo: vimeo.com/ID, player.vimeo.com/video/ID
    """
    if not url:
        return ''

    url = str(url).strip()

    # YouTube patterns
    youtube_patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]+)',
    ]

    for pattern in youtube_patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            return f'https://www.youtube.com/embed/{video_id}?rel=0&modestbranding=1'

    # Vimeo patterns
    vimeo_patterns = [
        r'(?:https?://)?(?:www\.)?vimeo\.com/(\d+)',
        r'(?:https?://)?player\.vimeo\.com/video/(\d+)',
    ]

    for pattern in vimeo_patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            return f'https://player.vimeo.com/video/{video_id}?title=0&byline=0&portrait=0'

    # If no pattern matched, return original URL (might already be embed URL)
    return url


@register.filter
def get_item(dictionary, key):
    """Get an item from a dictionary using a variable key."""
    if dictionary is None:
        return None
    return dictionary.get(key)


@register.filter
def percentage(value, total):
    """Calculate percentage of value over total."""
    if not total or total == 0:
        return 0
    return (value / total) * 100


@register.filter
def is_course_lesson(lesson):
    """True when the lesson belongs to the certificate-bearing course
    (numbers 1..CERTIFICATE_LESSON_COUNT). Use to gate UI that displays
    the lesson number, since post-course lessons (operational + extras)
    are deliberately rendered without numbers per the v3.01 contract.
    """
    if lesson is None:
        return False
    from apps.content.views import CERTIFICATE_LESSON_COUNT
    return lesson.number <= CERTIFICATE_LESSON_COUNT
