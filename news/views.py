from django.shortcuts import render, get_object_or_404,redirect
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
    breaking_news = NewsArticle.objects.filter(is_breaking=True).order_by('-created_at')[:6]
    # Ab pinned khabrein hamesha sabse upar aayengi!
    latest_news = NewsArticle.objects.all().order_by('-is_pinned', '-created_at')[:12]
    
    # Har Category ki 4-4 latest khabrein (Category-wise blocks ke liye)
    category_sections = []
    for cat in categories:
        cat_articles = NewsArticle.objects.filter(category=cat).order_by('-created_at')[:4]
        if cat_articles.exists():
            category_sections.append({
                'category': cat,
                'articles': cat_articles,
            })

    videos = VideoNews.objects.all().order_by('-created_at')[:4]
    latest_epaper = EPaper.objects.order_by('-publish_date').first()

    # Gaon / Tehsil Search — पत्रकार (Reporters) और सदस्य (Members) की अलग-अलग सूची
    village_query = request.GET.get('gaon', '').strip()
    reporters_qs = TeamMember.objects.filter(status='approved', role='reporter').order_by('-joined_at')
    members_qs = TeamMember.objects.filter(status='approved', role='member').order_by('-joined_at')

    if village_query:
        location_filter = (
            Q(village__icontains=village_query) |
            Q(tehsil__icontains=village_query) |
            Q(district__icontains=village_query)
        )
        reporters_list = reporters_qs.filter(location_filter)[:5]
        members_list = members_qs.filter(location_filter)[:5]
    else:
        reporters_list = reporters_qs[:5]
        members_list = members_qs[:5]

    # Visitor Stats
    today = timezone.localdate()
    stats = {
        'today': SiteVisit.objects.filter(visit_date=today).count(),
        'weekly': SiteVisit.objects.filter(visit_date__gte=today - timedelta(days=7)).count(),
        'monthly': SiteVisit.objects.filter(visit_date__gte=today - timedelta(days=30)).count(),
        'overall': SiteVisit.objects.count(),
    }

    context = {
        'breaking_news': breaking_news,
        'latest_news': latest_news,  # Yahan fix kiya hai
        'category_sections': category_sections,
        'videos': videos,
        'latest_epaper': latest_epaper,
        'reporters_list': reporters_list,
        'members_list': members_list,
        'total_reporters_count': reporters_qs.count(),
        'total_members_count': members_qs.count(),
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

def epaper_archive(request):
    filter_date = request.GET.get('date', '').strip()
    epapers = EPaper.objects.all().order_by('-publish_date')
    if filter_date:
        epapers = epapers.filter(publish_date=filter_date)

    return render(request, 'frontend/epaper.html', {
        'epapers': epapers,
        'filter_date': filter_date,
    })

def news_detail_by_id(request, pk):
    article = get_object_or_404(NewsArticle, pk=pk)
    return redirect('news_detail', slug=article.slug)