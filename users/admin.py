from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from .models import CustomUser, CodeVerify, TelegramUser


admin.site.unregister(Group)

@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ['telegram_id', 'first_name', 'username']
    search_fields = ['telegram_id', 'first_name', 'username']
    ordering = ['-telegram_id']


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'auth_status', 'is_active')
    list_filter = ('auth_status', 'is_active')
    search_fields = ('username', 'email')

    fieldsets = UserAdmin.fieldsets + (
        ('Qo\'shimcha', {'fields': ('auth_status', 'telegram_account')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'auth_status'),
        }),
    )


@admin.register(CodeVerify)
class CodeVerifyAdmin(admin.ModelAdmin):
    list_display = ('user', 'verify_type', 'is_verified', 'created_at')
    list_filter = ('verify_type', 'is_verified')
