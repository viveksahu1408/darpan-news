from django.urls import path
from . import views

urlpatterns = [
    path('join/', views.join_choice, name='join_team'),
    path('join/member/', views.join_member, name='join_member'),
    path('join/reporter/', views.join_reporter, name='join_reporter'),
    path('my-card/', views.search_id_card, name='search_id_card'),
    path('card/<str:card_number>/', views.view_id_card, name='view_id_card'),
    path('certificate/<str:card_number>/', views.view_certificate, name='view_certificate'),
    path('joining-letter/<str:card_number>/', views.view_joining_letter, name='view_joining_letter'),
    path('pro-letter/<str:card_number>/', views.view_pro_letter, name='view_pro_letter'),
    path('verify/<uuid:token>/', views.verify_card, name='verify_card'),
    path('directory/', views.team_directory, name='team_directory'),

]