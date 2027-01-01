from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = 'enquiries'

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='enquiries:create', permanent=False), name='index'),
    path('new/', views.enquiry_create, name='create'),
    path('success/<str:reference_code>/', views.enquiry_success, name='success'),
    path('my/', views.my_enquiries, name='my_enquiries'),
    path('<str:reference_code>/', views.enquiry_detail, name='detail'),
]
