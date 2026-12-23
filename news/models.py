from django.db import models
from django.utils.text import slugify
import re


class Category(models.Model):
    name = models.CharField(max_length=100)  # Jaise: कटनी विशेष, मध्य प्रदेश, राजनीति
    slug = models.SlugField(unique=True, blank=True)
    order = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class NewsArticle(models.Model):
    title = models.CharField(max_length=300)
    slug = models.SlugField(max_length=350, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='articles')
    location = models.CharField(max_length=100, default='कटनी')  # Gaon / Tehsil / Jila
    reporter_name = models.CharField(max_length=100, default='ब्यूरो रिपोर्ट')
    image = models.ImageField(upload_to='news_images/')
    summary = models.TextField(blank=True)
    content = models.TextField()
    youtube_url = models.URLField(blank=True, null=True)  # Agar khabar me YouTube video bhi ho
    is_breaking = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    news_source = models.CharField(max_length=200, default='संवाददाता / ब्यूरो रिपोर्ट', help_text='खबर का मूल स्रोत')
    is_fact_checked = models.BooleanField(default=True, help_text='तथ्य-जांच सत्यापित (Fact-Checked)')
    correction_note = models.TextField(blank=True, help_text='यदि खबर में कोई सुधार/स्पष्टीकरण हो तो यहाँ लिखें')
    is_pinned = models.BooleanField(default=False, help_text="मुख्य खबर को सबसे ऊपर पिन करें")

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title, allow_unicode=True)
            self.slug = f"{base_slug}-{NewsArticle.objects.count() + 1}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class VideoNews(models.Model):
    title = models.CharField(max_length=250)
    youtube_url = models.URLField()  # YouTube link (@darpan24news24)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_embed_url(self):
        url = (self.youtube_url or "").strip()
        # watch?v=, youtu.be/, embed/, shorts/, live/ sabhi links se 11-character ID nikalega
        match = re.search(r'(?:v=|youtu\.be/|embed/|shorts/|live/)([A-Za-z0-9_-]{11})', url)
        if match:
            return f"https://www.youtube.com/embed/{match.group(1)}"
        return url

    def __str__(self):
        return self.title

class NewsMediaImage(models.Model):
    image = models.ImageField(upload_to='news_inline_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)



class EPaper(models.Model):
    title = models.CharField(max_length=150)  # Jaise: साप्ताहिक अंक - 09 दिसम्बर 2026
    publish_date = models.DateField()
    pdf_file = models.FileField(upload_to='epapers/')
    cover_image = models.ImageField(upload_to='epaper_covers/', blank=True, null=True)

    def __str__(self):
        return self.title


class Advertisement(models.Model):
    POSITION_CHOICES = [
        ('top_banner', 'Top Header Banner (728x90)'),
        ('sidebar_slider', 'Sidebar Sliding Poster'),
        ('in_article', 'News Ke Beech Ka Banner'),
    ]
    title = models.CharField(max_length=150)  # Advertiser ka naam
    position = models.CharField(max_length=30, choices=POSITION_CHOICES, default='sidebar_slider')
    banner_image = models.ImageField(upload_to='ads/')
    redirect_url = models.URLField(blank=True, null=True)  # Click karne par kahan jaye
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.position})"


class SiteVisit(models.Model):
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    visit_date = models.DateField(auto_now_add=True)
    visited_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ip_address} - {self.visit_date}"

class SiteSettings(models.Model):
    site_title = models.CharField(max_length=200, default='मध्य भारत का आईना | Darpan 24 News')
    meta_description = models.TextField(default='कटनी, मध्य प्रदेश और देश-दुनिया की ताज़ा, तेज़ और निष्पक्ष खबरें। RNI: MPHIN/25/3647')
    meta_keywords = models.CharField(max_length=300, default='Katni News, MP News, Madhya Bharat Ka Aina, Darpan 24 News, Hindi Samachar')
    google_verification_code = models.CharField(max_length=200, blank=True, help_text='Google Search Console HTML tag content')
    adsense_header_script = models.TextField(blank=True, help_text='Google AdSense <script async src=...> code')
    adsense_in_article_code = models.TextField(blank=True, help_text='Khabaar ke beech dikhne wala AdSense unit code')
    adsense_sidebar_code = models.TextField(blank=True, help_text='Sidebar me dikhne wala AdSense unit code')
    ads_txt_content = models.TextField(blank=True, help_text='google.com, pub-0000000000000000, DIRECT, f08c47fec0942fa0')
    google_analytics_id = models.CharField(max_length=50, blank=True, help_text='Google Analytics Measurement ID (G-XXXXXXXXXX)')
    member_whatsapp_group = models.URLField(blank=True, help_text='वार्षिक सदस्यों के लिए विशेष व्हाट्सऐप ग्रुप लिंक')

    def __str__(self):
        return "Website SEO & AdSense Settings"
    