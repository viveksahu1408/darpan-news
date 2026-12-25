from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse

from news.models import (
    Category,
    NewsArticle,
    VideoNews,
    EPaper,
    Advertisement,
    SiteVisit,
    SiteSettings,
    NewsMediaImage,
)
from team.models import TeamMember, ReporterDesignation


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('custom_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('custom_dashboard')
        else:
            messages.error(request, 'गलत यूज़रनेम या पासवर्ड! कृपया सही एडमिन लॉगिन डालें।')

    return render(request, 'admin_panel/login.html')


def admin_logout(request):
    logout(request)
    return redirect('admin_login')


@login_required(login_url='/admin-panel/login/')
def dashboard(request):
    if not request.user.is_staff:
        return redirect('admin_login')

    today = timezone.localdate()
    pending_reporters = TeamMember.objects.filter(role='reporter', status='pending').order_by('-joined_at')
    pending_members = TeamMember.objects.filter(role='member', status='pending').order_by('-joined_at')

    stats = {
        'today': SiteVisit.objects.filter(visit_date=today).count(),
        'weekly': SiteVisit.objects.filter(visit_date__gte=today - timedelta(days=7)).count(),
        'monthly': SiteVisit.objects.filter(visit_date__gte=today - timedelta(days=30)).count(),
        'overall': SiteVisit.objects.count(),
        'total_news': NewsArticle.objects.count(),
        'pending_reporters': pending_reporters.count() + pending_members.count(),
        'total_team': TeamMember.objects.filter(status='approved').count(),
    }

    categories = Category.objects.all().order_by('order', 'id')
    recent_news = NewsArticle.objects.all().order_by('-created_at')[:15]
    approved_team = TeamMember.objects.filter(status='approved').order_by('-joined_at')[:30]
    ads = Advertisement.objects.all().order_by('-created_at')
    videos = VideoNews.objects.all().order_by('-created_at')[:10]
    epapers = EPaper.objects.all().order_by('-publish_date')[:5]
    designations = ReporterDesignation.objects.all()

    return render(request, 'admin_panel/dashboard.html', {
        'stats': stats,
        'categories': categories,
        'recent_news': recent_news,
        'pending_reporters': pending_reporters,
        'pending_members': pending_members,
        'approved_team': approved_team,
        'ads': ads,
        'videos': videos,
        'epapers': epapers,
        'designations': designations,
        'site_settings': SiteSettings.objects.first(),
    })


@login_required(login_url='/admin-panel/login/')
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        order = request.POST.get('order', 0) or 0
        if name:
            Category.objects.create(name=name, order=int(order))
            messages.success(request, f'नई श्रेणी "{name}" जुड़ गई है!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def publish_news(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        category_id = request.POST.get('category')
        location = request.POST.get('location', 'कटनी').strip()
        reporter_name = request.POST.get('reporter_name', 'ब्यूरो रिपोर्ट').strip()
        summary = request.POST.get('summary', '').strip()
        content = request.POST.get('content', '').strip()
        youtube_url = request.POST.get('youtube_url', '').strip()
        is_breaking = request.POST.get('is_breaking') == 'on'
        is_featured = request.POST.get('is_featured') == 'on'
        image = request.FILES.get('image')

        if title and category_id and content and image:
            category = get_object_or_404(Category, id=category_id)
            NewsArticle.objects.create(
                title=title,
                category=category,
                location=location,
                reporter_name=reporter_name,
                summary=summary,
                content=content,
                youtube_url=youtube_url or None,
                is_breaking=is_breaking,
                is_featured=is_featured,
                image=image,
            )
            messages.success(request, 'खबर सफलतापूर्वक वेबसाइट पर लाइव हो गई है!')
        else:
            messages.error(request, 'कृपया शीर्षक, श्रेणी, फोटो और पूरी खबर भरें!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def toggle_breaking(request, news_id):
    article = get_object_or_404(NewsArticle, id=news_id)
    article.is_breaking = not article.is_breaking
    article.save(update_fields=['is_breaking'])
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def delete_news(request, news_id):
    article = get_object_or_404(NewsArticle, id=news_id)
    article.delete()
    messages.success(request, 'खबर डिलीट कर दी गई है।')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def handle_reporter(request, member_id, action):
    member = get_object_or_404(TeamMember, id=member_id)

    if action == 'approve':
        member.status = 'approved'
        # अगर पहले से असली कार्ड नंबर नहीं है (या PEND- वाला टेम्परेरी है), तो नया यूनिक नंबर बनाएं
        if not member.card_number or member.card_number.startswith('PEND-'):
            prefix = "MBKAAINA-REP" if member.role == 'reporter' else "MBKAAINA-MEM"
            num = TeamMember.objects.filter(role=member.role, status='approved').count() + 101
            new_card = f"{prefix}-{num}"

            # जब तक यूनिक नंबर न मिल जाए, तब तक +1 करते रहें
            while TeamMember.objects.filter(card_number=new_card).exclude(id=member.id).exists():
                num += 1
                new_card = f"{prefix}-{num}"

            member.card_number = new_card

        member.save()
        messages.success(request, f'{member.full_name} को Approve कर दिया गया! कार्ड नं.: {member.card_number}')

    elif action == 'reject':
        member.status = 'rejected'
        member.save()
        messages.warning(request, f'{member.full_name} का आवेदन Reject कर दिया गया।')

    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def add_advertisement(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        position = request.POST.get('position', 'sidebar_slider')
        redirect_url = request.POST.get('redirect_url', '').strip()
        banner_image = request.FILES.get('banner_image')
        if title and banner_image:
            Advertisement.objects.create(
                title=title,
                position=position,
                redirect_url=redirect_url or None,
                banner_image=banner_image,
                is_active=True,
            )
            messages.success(request, 'विज्ञापन बैनर लाइव हो गया है!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def delete_ad(request, ad_id):
    ad = get_object_or_404(Advertisement, id=ad_id)
    ad.delete()
    messages.success(request, 'विज्ञापन हटा दिया गया।')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def add_video(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        youtube_url = request.POST.get('youtube_url', '').strip()
        if title and youtube_url:
            VideoNews.objects.create(title=title, youtube_url=youtube_url)
            messages.success(request, 'YouTube वीडियो वेबसाइट पर जुड़ गया है!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def add_epaper(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        publish_date = request.POST.get('publish_date')
        pdf_file = request.FILES.get('pdf_file')
        if title and publish_date and pdf_file:
            EPaper.objects.create(title=title, publish_date=publish_date, pdf_file=pdf_file)
            messages.success(request, 'साप्ताहिक ई-पेपर अपलोड हो गया है!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def save_seo_adsense(request):
    if request.method == 'POST':
        cfg, _ = SiteSettings.objects.get_or_create(id=1)
        cfg.site_title = request.POST.get('site_title', cfg.site_title).strip()
        cfg.meta_description = request.POST.get('meta_description', cfg.meta_description).strip()
        cfg.meta_keywords = request.POST.get('meta_keywords', cfg.meta_keywords).strip()
        cfg.google_verification_code = request.POST.get('google_verification_code', '').strip()
        cfg.adsense_header_script = request.POST.get('adsense_header_script', '').strip()
        cfg.adsense_in_article_code = request.POST.get('adsense_in_article_code', '').strip()
        cfg.ads_txt_content = request.POST.get('ads_txt_content', '').strip()
        cfg.save()
        messages.success(request, 'SEO और Google AdSense सेटिंग्स सेव हो गई हैं!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def upload_inline_image(request):
    if request.method == 'POST' and request.FILES.get('image'):
        img_obj = NewsMediaImage.objects.create(image=request.FILES['image'])
        return JsonResponse({'url': img_obj.image.url})
    return JsonResponse({'error': 'No image uploaded'}, status=400)


@login_required(login_url='/admin-panel/login/')
def toggle_pin_news(request, news_id):
    article = get_object_or_404(NewsArticle, id=news_id)
    article.is_pinned = not article.is_pinned
    article.save()
    status_msg = "पिन कर दी गई है (सबसे ऊपर दिखेगी)!" if article.is_pinned else "अनपिन कर दी गई है।"
    messages.success(request, f'खबर "{article.title}" {status_msg}')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def add_designation(request):
    if request.method == 'POST':
        name_hi = request.POST.get('name_hi', '').strip()
        name_en = request.POST.get('name_en', '').strip()
        if name_hi and name_en:
            ReporterDesignation.objects.create(name_hi=name_hi, name_en=name_en)
            messages.success(request, f'नया पदनाम "{name_hi} ({name_en})" जोड़ दिया गया!')
    return redirect('custom_dashboard')


@login_required(login_url='/admin-panel/login/')
def delete_designation(request, des_id):
    get_object_or_404(ReporterDesignation, id=des_id).delete()
    messages.success(request, 'पदनाम हटा दिया गया!')
    return redirect('custom_dashboard')
