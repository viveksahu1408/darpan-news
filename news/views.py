from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import Category, NewsArticle, VideoNews, EPaper, Advertisement, SiteVisit
from team.models import TeamMember


def _track_visit(request):
    # Visitor counter: har din ek IP ki ek visit record karega
    ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if ip:
        ip = ip.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    today = timezone.localdate()
    if not SiteVisit.objects.filter(ip_address=ip, visit_date=today).exists():
        SiteVisit.objects.create(ip_address=ip)


def home(request):
    _track_visit(request)

    categories = Category.objects.all().order_by('order', 'id')
    breaking_news = NewsArticle.objects.filter(is_breaking=True).order_by('-created_at')[:8]
    featured_news = NewsArticle.objects.filter(is_featured=True).order_by('-created_at')[:5]
    latest_news = NewsArticle.objects.all().order_by('-created_at')[:20]
    videos = VideoNews.objects.all().order_by('-created_at')[:6]
    latest_epaper = EPaper.objects.order_by('-publish_date').first()

    # Ads (Top, Sidebar Slider, In-Article)
    top_ads = Advertisement.objects.filter(position='top_banner', is_active=True)
    sidebar_ads = Advertisement.objects.filter(position='sidebar_slider', is_active=True)

    # Gaon / Tehsil Search for Members & Reporters on Home Page
    village_query = request.GET.get('gaon', '').strip()
    team_list = TeamMember.objects.filter(status='approved').order_by('-joined_at')
    if village_query:
        team_list = team_list.filter(
            Q(village__icontains=village_query) |
            Q(tehsil__icontains=village_query) |
            Q(district__icontains=village_query)
        )
    else:
        team_list = team_list[:12]

    # Visitor Stats (Today, Weekly, Monthly, Overall)
    today = timezone.localdate()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    stats = {
        'today': SiteVisit.objects.filter(visit_date=today).count(),
        'weekly': SiteVisit.objects.filter(visit_date__gte=week_ago).count(),
        'monthly': SiteVisit.objects.filter(visit_date__gte=month_ago).count(),
        'overall': SiteVisit.objects.count(),
    }

    context = {
        'categories': categories,
        'breaking_news': breaking_news,
        'featured_news': featured_news,
        'latest_news': latest_news,
        'videos': videos,
        'latest_epaper': latest_epaper,
        'top_ads': top_ads,
        'sidebar_ads': sidebar_ads,
        'team_list': team_list,
        'village_query': village_query,
        'stats': stats,
    }
    return render(request, 'frontend/home.html', context)


def category_news(request, slug):
    category = get_object_or_404(Category, slug=slug)
    categories = Category.objects.all().order_by('order', 'id')
    articles = NewsArticle.objects.filter(category=category).order_by('-created_at')
    sidebar_ads = Advertisement.objects.filter(position='sidebar_slider', is_active=True)
    return render(request, 'frontend/category.html', {
        'category': category,
        'categories': categories,
        'articles': articles,
        'sidebar_ads': sidebar_ads,
    })


def news_detail(request, slug):
    article = get_object_or_404(NewsArticle, slug=slug)
    article.views_count += 1
    article.save(update_fields=['views_count'])

    categories = Category.objects.all().order_by('order', 'id')
    related_news = NewsArticle.objects.filter(category=article.category).exclude(id=article.id).order_by('-created_at')[:4]
    in_article_ads = Advertisement.objects.filter(position='in_article', is_active=True)
    sidebar_ads = Advertisement.objects.filter(position='sidebar_slider', is_active=True)

    return render(request, 'frontend/news_detail.html', {
        'article': article,
        'categories': categories,
        'related_news': related_news,
        'in_article_ads': in_article_ads,
        'sidebar_ads': sidebar_ads,
    })

def about_us(request):
    categories = Category.objects.all().order_by('order', 'id')
    return render(request, 'frontend/about.html', {'categories': categories})


def contact_us(request):
    categories = Category.objects.all().order_by('order', 'id')
    return render(request, 'frontend/contact.html', {'categories': categories})


def privacy_policy(request):
    categories = Category.objects.all().order_by('order', 'id')
    return render(request, 'frontend/privacy.html', {'categories': categories})


def terms_conditions(request):
    categories = Category.objects.all().order_by('order', 'id')
    return render(request, 'frontend/terms.html', {'categories': categories})
