from rest_framework import serializers
from django.core.mail import send_mail

from django.conf import settings
from .models import CustomUser, CodeVerify



class SignUpSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        user = CustomUser.objects.filter(email=value).first()
        if user:
            if user.auth_status == CustomUser.AuthStatus.DONE:
                raise serializers.ValidationError("Bu email allaqachon ro'yxatdan o'tgan")
            else:
                user.delete()
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Parol kamida 8 ta belgi bo'lishi kerak")
        if not value.isalnum():
            raise serializers.ValidationError("Parol faqat son va xarflardan iborat bo'lsin")
        if value[0].isdigit():
            raise serializers.ValidationError("Parol raqam bilan boshlanmasin")
        return value


    def create(self, validated_data):
        user = CustomUser(
            email=validated_data['email'],
            auth_status=CustomUser.AuthStatus.NEW
        )
        user.set_password(validated_data['password'])
        user.save()

        code = user.generate_code(verify_type='email')
        send_mail(
            subject="Tasdiqlash kodi",
            message=f"Sizning kodingiz: {code}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email]
        )
        return user


class VerifyEmailSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()
    code = serializers.CharField(max_length=6)

    def validate(self, data):
        user_id = data['user_id']
        code = data['code']

        user = CustomUser.objects.filter(id=user_id).first()
        if not user:
            raise serializers.ValidationError("Foydalanuvchi topilmadi")

        code_verify = CodeVerify.objects.filter(user=user,code=code,is_verified=False).first()

        if not code_verify:
            raise serializers.ValidationError("Kod noto'g'ri")

        if code_verify.is_expired():
            raise serializers.ValidationError("Kod muddati o'tgan")

        data['user'] = user
        data['code_verify'] = code_verify
        return data


class UpdateProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    username = serializers.CharField(required=False)
    telegram_id = serializers.IntegerField(required=False, write_only=True)  # yangi qator

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'telegram_id']

    def validate_username(self, value):
        if CustomUser.objects.filter(username=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("Bu username band")
        return value

    def update(self, instance, validated_data):
        telegram_id = validated_data.pop('telegram_id', None)  # olib tashlaymiz

        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.username = validated_data.get('username', instance.username)
        instance.auth_status = CustomUser.AuthStatus.DONE

        # Telegram ID ni bog'lash
        if telegram_id:
            from users.models import TelegramUser
            tg_user = TelegramUser.objects.filter(telegram_id=telegram_id).first()
            if tg_user:
                instance.telegram_account = tg_user

        instance.save()
        return instance


class EditProfileSerializer(serializers.ModelSerializer):
    old_password = serializers.CharField(write_only=True, required=False)
    new_password = serializers.CharField(write_only=True, required=False)
    confirm_password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'email',
                  'old_password', 'new_password', 'confirm_password']

    def validate_username(self, value):
        user = self.instance
        if CustomUser.objects.filter(username=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("Bu username band")
        return value

    def validate_email(self, value):
        user = self.instance
        if CustomUser.objects.filter(email=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("Bu email band")
        return value

    def validate(self, data):
        user = self.instance
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')

        if any([old_password, new_password, confirm_password]):
            if not user.check_password(old_password):
                raise serializers.ValidationError("Eski parol noto'g'ri")
            if new_password != confirm_password:
                raise serializers.ValidationError("Yangi parollar mos emas")
        return data

    def update(self, instance, validated_data):
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.username = validated_data.get('username', instance.username)
        instance.email = validated_data.get('email', instance.email)

        new_password = validated_data.get('new_password')
        if new_password:
            instance.set_password(new_password)

        instance.save()
        return instance



class LoginSerializer(serializers.Serializer):
    login = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        login = data.get('login')
        password = data.get('password')

        if '@' in login:
            user = CustomUser.objects.filter(email=login).first()
        else:
            user = CustomUser.objects.filter(username=login).first()

        if not user:
            raise serializers.ValidationError("Foydalanuvchi topilmadi")

        if not user.check_password(password):
            raise serializers.ValidationError("Parol noto'g'ri")

        if user.auth_status != CustomUser.AuthStatus.DONE:
            raise serializers.ValidationError("Avval ro'yxatdan o'ting")

        data['user'] = user
        return data
