from django.contrib import admin
from .models import Category, NewsArticle, VideoNews, EPaper, Advertisement, SiteVisit

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')

@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'location', 'is_breaking', 'views_count', 'created_at')
    list_filter = ('category', 'is_breaking', 'created_at')
    search_fields = ('title', 'location', 'reporter_name')

admin.site.register(VideoNews)
admin.site.register(EPaper)
admin.site.register(Advertisement)
admin.site.register(SiteVisit)