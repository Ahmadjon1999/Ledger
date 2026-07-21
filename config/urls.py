from django.views.generic import TemplateView
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import (TokenObtainPairView, TokenRefreshView)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/token/', TokenObtainPairView.as_view()),  # Login
    path('api/token/refresh/', TokenRefreshView.as_view()),  # Refresh

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),


    path("user/", include("users.urls")),
    path("transaction/", include("transactions.urls")),
    path('', TemplateView.as_view(template_name='index.html')),


]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
