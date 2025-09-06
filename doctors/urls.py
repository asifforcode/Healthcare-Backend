"""
URL patterns for doctor management endpoints.
"""
from django.urls import path
from . import views

app_name = 'doctors'

urlpatterns = [
    # Doctor CRUD operations
    path('', views.create_doctor, name='create_doctor'),  # POST
    path('list/', views.list_doctors, name='list_doctors'),  # GET
    path('public/', views.public_doctor_list, name='public_doctor_list'),  # GET (public)
    path('<int:doctor_id>/', views.get_doctor_detail, name='get_doctor_detail'),  # GET
    path('<int:doctor_id>/update/', views.update_doctor, name='update_doctor'),  # PUT/PATCH
    path('<int:doctor_id>/delete/', views.delete_doctor, name='delete_doctor'),  # DELETE
]
