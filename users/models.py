from uuid import uuid4
import string
import random
from datetime import timedelta

from django.utils.timezone import now
from django.db import models
from django.contrib.auth.models import AbstractUser
from rest_framework_simplejwt.tokens import RefreshToken


from config.settings import Time_for_email

class BaseColumns(models.Model):
    id = models.UUIDField(primary_key=True, editable=False, default=uuid4)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TelegramUser(BaseColumns):
    telegram_id = models.BigIntegerField(unique=True)
    first_name = models.CharField(max_length=255, null=True, blank=True)
    username = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.telegram_id})"



class CustomUser(AbstractUser, BaseColumns):
    class AuthStatus(models.TextChoices):
        NEW = "new", "new"
        VERIFY = "verify", "verify"
        DONE = "done", "done"


    auth_status = models.CharField(max_length=6, choices=AuthStatus.choices, default=AuthStatus.NEW)
    telegram_account = models.ForeignKey(to='TelegramUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='app_user')

    def __str__(self):
        return self.username

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'


    def generate_code(self, verify_type):
        data = string.ascii_letters + string.digits
        code = "".join([data[random.randint(0, len(data) - 1)] for i in range(6)])
        CodeVerify.objects.create(
            user=self,
            code=code,
            verify_type=verify_type
        )
        return code

    def token(self):
        refresh = RefreshToken.for_user(self)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }

    def username_check(self):
        if not self.username:
            temp_username = str(self.id).split("-")[-1]
            while CustomUser.objects.filter(username=temp_username).exists():
                temp_username += str(random.randint(2, 11))

            self.username = temp_username


    def email_check(self):
        if self.email:
            temp_email = self.email.lower()
            self.email = temp_email


    def password_hashing(self):
        if not self.password.startswith('pbkdf2_sha256'):
            self.set_password(self.password)


    def save(self, *args, **kwargs):
        if self._state.adding:
            self.username_check()
            self.email_check()
            self.password_hashing()
        super().save(*args, **kwargs)





class CodeVerify(BaseColumns):
    class VerifyType(models.TextChoices):
        EMAIL = "email", "Email"


    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    verify_type = models.CharField(max_length=5, choices=VerifyType.choices, default=VerifyType.EMAIL)
    is_verified = models.BooleanField(default=False)


    class Meta:
        ordering = ["-created_at"]

    def is_expired(self):
        expiry_time = self.created_at + timedelta(minutes=Time_for_email)
        return now() > expiry_time





