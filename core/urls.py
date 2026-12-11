from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.contrib.sitemaps.views import sitemap
from news.sitemaps import NewsSitemap, CategorySitemap
from news.models import SiteSettings

sitemaps = {
    'news': NewsSitemap,
    'categories': CategorySitemap,
}


def robots_txt(request):
    domain = request.build_absolute_uri('/')[:-1]
    content = f"User-agent: *\nAllow: /\nDisallow: /admin-panel/\nDisallow: /dj-admin/\nSitemap: {domain}/sitemap.xml\n"
    return HttpResponse(content, content_type="text/plain")


def ads_txt(request):
    site_cfg = SiteSettings.objects.first()
    content = site_cfg.ads_txt_content if (site_cfg and site_cfg.ads_txt_content) else "# Add AdSense ads.txt from Admin Panel"
    return HttpResponse(content, content_type="text/plain")


urlpatterns = [
    path('dj-admin/', admin.site.urls),
    path('admin-panel/', include('custom_admin.urls')),
    path('team/', include('team.urls')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('ads.txt', ads_txt, name='ads_txt'),
    path('', include('news.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

