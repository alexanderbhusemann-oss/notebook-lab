from django.urls import path
from notes import views
urlpatterns = [path('', views.home), path('register/', views.register), path('login/', views.signin), path('logout/', views.signout), path('notes/<int:pk>/', views.detail), path('search/', views.search)]
