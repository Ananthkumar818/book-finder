from django.urls import path
from . import views


urlpatterns = [
    path('', views.search_view, name='search'),
    path('book/<str:olid>/', views.detail_view, name='detail'),
]