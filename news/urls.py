from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('category/<str:slug>/', views.category_news, name='category_news'),
    path('n/<int:pk>/', views.news_detail_by_id, name='news_detail_short'),
    path('news/<str:slug>/', views.news_detail, name='news_detail'),
    path('about-us/', views.about_us, name='about_us'),
    path('contact-us/', views.contact_us, name='contact_us'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('terms-conditions/', views.terms_conditions, name='terms_conditions'),
    path('e-paper/', views.epaper_archive, name='epaper_archive'),


]