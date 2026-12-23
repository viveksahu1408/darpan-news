from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='custom_dashboard'),
    path('login/', views.admin_login, name='admin_login'),
    path('logout/', views.admin_logout, name='admin_logout'),
    path('add-category/', views.add_category, name='add_category'),
    path('publish-news/', views.publish_news, name='publish_news'),
    path('toggle-breaking/<int:news_id>/', views.toggle_breaking, name='toggle_breaking'),
    path('delete-news/<int:news_id>/', views.delete_news, name='delete_news'),
    path('reporter/<int:member_id>/<str:action>/', views.handle_reporter, name='handle_reporter'),
    path('add-ad/', views.add_advertisement, name='add_advertisement'),
    path('delete-ad/<int:ad_id>/', views.delete_ad, name='delete_ad'),
    path('add-video/', views.add_video, name='add_video'),
    path('add-epaper/', views.add_epaper, name='add_epaper'),
    path('save-seo-adsense/', views.save_seo_adsense, name='save_seo_adsense'),
    path('upload-inline-image/', views.upload_inline_image, name='upload_inline_image'),
    path('news/<int:news_id>/toggle-pin/', views.toggle_pin_news, name='toggle_pin_news'),
    path('designation/add/', views.add_designation, name='add_designation'),
    path('designation/<int:des_id>/delete/', views.delete_designation, name='delete_designation'),

]