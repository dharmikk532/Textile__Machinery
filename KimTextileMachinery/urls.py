"""
URL configuration for KimTextileMachinery project.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'Kim Textile Machinery Administration'
admin.site.site_title = 'Kim Textile Machinery Admin'
admin.site.index_title = 'Site & Catalogue Management'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('categories/', include('categories.urls')),
    path('machinery/', include('machinery.urls')),
    path('specifications/', include('specifications.urls')),
    path('enquiries/', include('enquiries.urls')),
    path('dashboard/', include('dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = 'core.views.custom_403'
handler404 = 'core.views.custom_404'
handler500 = 'core.views.custom_500'
