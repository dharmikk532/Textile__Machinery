from django.urls import path

from . import views

app_name = 'specifications'

urlpatterns = [
    path('', views.specification_catalog, name='catalog'),
    path('compare/', views.compare_machinery, name='compare'),
]
