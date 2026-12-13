from .models import Category, SiteSettings, Advertisement


def global_site_data(request):
    return {
        'categories': Category.objects.all().order_by('order', 'id'),
        'site_settings': SiteSettings.objects.first(),
        'top_ads': Advertisement.objects.filter(position='top_banner', is_active=True).order_by('-created_at'),
        'sidebar_ads': Advertisement.objects.filter(position='sidebar_slider', is_active=True).order_by('-created_at'),
        'in_article_ads': Advertisement.objects.filter(position='in_article', is_active=True).order_by('-created_at'),
    }
