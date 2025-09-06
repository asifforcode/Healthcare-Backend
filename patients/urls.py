"""
URL patterns for patient management endpoints.
"""
from django.urls import path
from . import views

app_name = 'patients'

urlpatterns = [
    # Patient CRUD operations
    path('', views.create_patient, name='create_patient'),  # POST
    path('list/', views.list_patients, name='list_patients'),  # GET
    path('<int:patient_id>/', views.get_patient_detail, name='get_patient_detail'),  # GET
    path('<int:patient_id>/update/', views.update_patient, name='update_patient'),  # PUT/PATCH
    path('<int:patient_id>/delete/', views.delete_patient, name='delete_patient'),  # DELETE
    path('<int:patient_id>/restore/', views.restore_patient, name='restore_patient'),  # POST
]
