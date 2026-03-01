"""
Authentication API URLs.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from modules.authentication.api.v1.views import (
    CustomTokenObtainPairView,
    RegisterView,
    ProfileView,
    ChangePasswordView,
    GoogleOAuthView,
)

urlpatterns = [
    path("login/", CustomTokenObtainPairView.as_view(), name="token_obtain"),
    path("refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("register/", RegisterView.as_view(), name="register"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("change-password/", ChangePasswordView.as_view(), name="change_password"),
    path("google/", GoogleOAuthView.as_view(), name="google_oauth"),
]
