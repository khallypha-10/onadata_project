from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('forms/', views.OnadataFormsAPIView.as_view(), name='api-forms'),
    path('forms/<str:form_id>/submissions/', views.OnadataFormSubmissionsAPIView.as_view(), name='api-form-submissions'),
    path('profile/', views.UserProfileAPIView.as_view(), name='api-profile'),
    path('cache/management/', views.CacheManagementAPIView.as_view(), name='api-cache-management'),
]
