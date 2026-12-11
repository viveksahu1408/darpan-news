from .models import Category, SiteSettings


def global_site_data(request):
    return {
        'categories': Category.objects.all().order_by('order', 'id'),
        'site_settings': SiteSettings.objects.first(),
    }
