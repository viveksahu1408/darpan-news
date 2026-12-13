from django.urls import path
from . import views

urlpatterns = [
    path('join/', views.join_team, name='join_team'),
    path('my-card/', views.search_id_card, name='search_id_card'),
    path('card/<str:card_number>/', views.view_id_card, name='view_id_card'),
    path('verify/<uuid:token>/', views.verify_card, name='verify_card'),
    path('directory/', views.team_directory, name='team_directory'),
]
