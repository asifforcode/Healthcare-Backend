"""
URL patterns for patient-doctor mapping endpoints.
"""
from django.urls import path
from . import views

app_name = 'mappings'

urlpatterns = [
    # Mapping CRUD operations
    path('', views.create_mapping, name='create_mapping'),  # POST
    path('list/', views.list_mappings, name='list_mappings'),  # GET
    path('<int:mapping_id>/', views.get_mapping_detail, name='get_mapping_detail'),  # GET
    path('<int:mapping_id>/update/', views.update_mapping, name='update_mapping'),  # PUT/PATCH
    path('<int:mapping_id>/delete/', views.delete_mapping, name='delete_mapping'),  # DELETE
    
    # Relationship queries
    path('patient/<int:patient_id>/doctors/', views.get_doctors_by_patient, name='get_doctors_by_patient'),  # GET
    path('doctor/<int:doctor_id>/patients/', views.get_patients_by_doctor, name='get_patients_by_doctor'),  # GET
]
