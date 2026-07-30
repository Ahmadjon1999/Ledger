from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import CustomUser, TelegramUser
from .permissions import IsVerified, IsDone
from .serializers import (SignUpSerializer, VerifyEmailSerializer,
                          UpdateProfileSerializer, EditProfileSerializer, LoginSerializer)



class SignUpView(APIView):
    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": "Emailga kod yuborildi",
                "user_id": str(user.id)
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class Code_verify(APIView):
    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            code_verify = serializer.validated_data['code_verify']

            code_verify.is_verified = True
            code_verify.save()

            user.auth_status = CustomUser.AuthStatus.VERIFY
            user.save()

            return Response({
                "message": "Tasdiqlandi",
                "token": user.token()
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateProfile(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def put(self, request):
        serializer = UpdateProfileSerializer(instance=request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()

            # Telegram ID ni bog'lash
            telegram_id = request.data.get("telegram_id")
            if telegram_id:
                tg_user = TelegramUser.objects.filter(telegram_id=telegram_id).first()
                if tg_user:
                    request.user.telegram_account = tg_user
                    request.user.save()

            return Response({
                "message": "Malumotlar o'zgartirildi",
                "data": serializer.data,
                "token": request.user.token()
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class EditProfile(APIView):
    permission_classes = [IsAuthenticated, IsDone]

    def put(self, request):
        serializer = EditProfileSerializer(instance=request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Profil yangilandi",
                "data": serializer.data,
                "token": request.user.token()
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class Login(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            return Response({
                "message": "Xush kelibsiz",
                "token": user.token()
            }, status=status.HTTP_200_OK)
        return Response(data=serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class Logout(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Chiqildi"}, status=status.HTTP_200_OK)
        except TokenError:
            return Response({"message": "Token noto'g'ri"}, status=status.HTTP_400_BAD_REQUEST)