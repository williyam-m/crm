"""
Authentication API Views — JWT login, register, OAuth, profile.
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from modules.authentication.services import AuthenticationService
from modules.authentication.api.v1.serializers import (
    CustomTokenObtainPairSerializer,
    RegisterSerializer,
    GoogleOAuthSerializer,
    ChangePasswordSerializer,
    UserProfileSerializer,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = AuthenticationService.register(serializer.validated_data)

        # Generate tokens
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "success": True,
                "message": "Registration successful.",
                "data": {
                    "user": UserProfileSerializer(user).data,
                    "tokens": {
                        "access": str(refresh.access_token),
                        "refresh": str(refresh),
                    },
                },
                "meta": {},
            },
            status=status.HTTP_201_CREATED,
        )


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(
            {"success": True, "message": "", "data": serializer.data, "meta": {}},
        )

    def patch(self, request):
        user = request.user
        for field in ["first_name", "last_name", "phone", "timezone", "language", "preferences"]:
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()
        serializer = UserProfileSerializer(user)
        return Response(
            {"success": True, "message": "Profile updated.", "data": serializer.data, "meta": {}},
        )


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"success": False, "message": "Current password is incorrect.", "data": None, "meta": {}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response(
            {"success": True, "message": "Password changed successfully.", "data": None, "meta": {}},
        )


class GoogleOAuthView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleOAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = AuthenticationService.handle_google_oauth(
            serializer.validated_data["access_token"],
            serializer.validated_data.get("id_token"),
        )

        return Response(
            {"success": True, "message": "OAuth initiated.", "data": result, "meta": {}},
        )
