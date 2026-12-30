from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    # Machinery
    path('machinery/', views.machinery_manage_list, name='machinery_list'),
    path('machinery/add/', views.machinery_create, name='machinery_create'),
    path('machinery/<int:pk>/edit/', views.machinery_edit, name='machinery_edit'),
    path('machinery/<int:pk>/delete/', views.machinery_delete, name='machinery_delete'),
    path('machinery/<int:pk>/specs/add/', views.machinery_spec_add, name='machinery_spec_add'),
    path('machinery/<int:pk>/specs/<int:spec_pk>/remove/', views.machinery_spec_remove, name='machinery_spec_remove'),
    # Categories
    path('categories/', views.category_manage_list, name='category_list'),
    path('categories/add/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    # Specifications
    path('specifications/', views.specification_manage_list, name='specification_list'),
    path('specifications/groups/add/', views.specification_group_create, name='specification_group_create'),
    path('specifications/definitions/add/', views.specification_def_create, name='specification_def_create'),
    path('specifications/definitions/<int:pk>/delete/', views.specification_def_delete, name='specification_def_delete'),
    # Enquiries
    path('enquiries/', views.enquiry_manage_list, name='enquiry_list'),
    path('enquiries/<int:pk>/', views.enquiry_manage_detail, name='enquiry_detail'),
    # Users
    path('users/', views.user_manage_list, name='user_list'),
]
