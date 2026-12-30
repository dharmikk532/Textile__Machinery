from django.urls import path

from . import views

app_name = 'enquiries'

urlpatterns = [
    path('new/', views.enquiry_create, name='create'),
    path('success/<str:reference_code>/', views.enquiry_success, name='success'),
    path('my/', views.my_enquiries, name='my_enquiries'),
    path('<str:reference_code>/', views.enquiry_detail, name='detail'),
]
