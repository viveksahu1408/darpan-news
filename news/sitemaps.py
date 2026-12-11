from django.contrib.sitemaps import Sitemap
from .models import NewsArticle, Category


class NewsSitemap(Sitemap):
    changefreq = "hourly"
    priority = 0.9

    def items(self):
        return NewsArticle.objects.all().order_by('-created_at')

    def lastmod(self, obj):
        return obj.created_at

    def location(self, obj):
        return f"/news/{obj.slug}/"


class CategorySitemap(Sitemap):
    changefreq = "daily"
    priority = 0.7

    def items(self):
        return Category.objects.all()

    def location(self, obj):
        return f"/category/{obj.slug}/"
