from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app.urls')),
    # auth and user management (register/login/logout)
    path('accounts/', include('app.pessoas.urls')),
]

