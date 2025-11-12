from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='login.html', next_page='login'), name='logout'),
    path('dashboard/', views.dashboard, name='pessoas_dashboard'),
    path('upload/', views.upload_documento, name='pessoas_upload'),
]
