import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter(name='render_rich_news')
def render_rich_news(value):
    if not value:
        return ''

    # 1. Safety ke liye HTML escape karo
    text = escape(value)

    # 2. YouTube links ko playable Video Player me badlo
    yt_pattern = re.compile(
        r'https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?[^\s<]*v=|shorts/|live/|embed/)|youtu\.be/)([A-Za-z0-9_-]{11})[^\s<]*'
    )
    def yt_replace(match):
        video_id = match.group(1)
        return (
            f'<div class="ratio ratio-16x9 my-4 rounded overflow-hidden shadow-sm border">'
            f'<iframe src="https://www.youtube.com/embed/{video_id}" '
            f'frameborder="0" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
            f'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>'
            f'</div>'
        )
    text = yt_pattern.sub(yt_replace, text)

    # 3. [IMG:url] tag ko photo me badlo
    img_tag_pattern = re.compile(r'\[IMG:\s*(https?://[^\s\]]+|/media/[^\s\]]+)\s*\]', re.IGNORECASE)
    def img_tag_replace(match):
        img_url = match.group(1)
        return (
            f'<div class="my-4 text-center">'
            f'<img src="{img_url}" class="img-fluid rounded shadow-sm border" style="max-height: 460px; object-fit: cover;" alt="News Image">'
            f'</div>'
        )
    text = img_tag_pattern.sub(img_tag_replace, text)

    # 4. Direct Image URL (.jpg/.jpeg/.png/.webp/.gif ya Google encrypted-tbn0 image URL) ko auto photo me badlo
    raw_img_pattern = re.compile(
        r'(?<!src=")(https?://(?:encrypted-tbn\d+\.gstatic\.com/images\?[^\s<"]+|[^\s<"]+\.(?:jpg|jpeg|png|webp|gif)(?:\?[^\s<"]*)?))',
        re.IGNORECASE
    )
    def raw_img_replace(match):
        img_url = match.group(1)
        return (
            f'<div class="my-4 text-center">'
            f'<img src="{img_url}" class="img-fluid rounded shadow-sm border" style="max-height: 460px; object-fit: cover;" alt="News Image">'
            f'</div>'
        )
    text = raw_img_pattern.sub(raw_img_replace, text)

    # 5. Line breaks ko <br> me badlo
    text = text.replace('\n', '<br>')
    return mark_safe(text)
