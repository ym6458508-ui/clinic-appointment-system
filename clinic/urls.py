from django.urls import path
from .views import (
    RegisterAPIView,
    CustomLoginView,
    CustomTokenRefreshView,
    DoctorListAPIView,
    AppointmentListCreateAPIView,
    AppointmentRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path('auth/register/', RegisterAPIView.as_view(), name='register'),
    path('auth/login/', CustomLoginView.as_view(), name='custom_login'),
    path('auth/token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
    path('doctors/', DoctorListAPIView.as_view(), name='doctor_list'),
    path('appointments/', AppointmentListCreateAPIView.as_view(), name='appointment_list_create'),
    path('appointments/<int:pk>/', AppointmentRetrieveUpdateDestroyAPIView.as_view(), name='appointment_detail'),
]
