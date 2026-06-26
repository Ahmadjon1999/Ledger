from django.urls import path

from . import views


urlpatterns = [
    path("signup/", views.SignUpView.as_view()),
    path("code-verify/", views.Code_verify.as_view()),
    path("update-info/", views.UpdateProfile.as_view()),
    path("login/", views.Login.as_view()),
    path("logout/", views.Logout.as_view()),

    path("edit-profile/", views.EditProfile.as_view()),
]