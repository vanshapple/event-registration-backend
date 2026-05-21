from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    # Django admin panel
    path('admin/', admin.site.urls),

    # All API routes — forwarded to events/urls.py
    path('api/', include('events.urls')),

]