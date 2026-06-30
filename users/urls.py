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


# eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzgyNzM1NzMzLCJpYXQiOjE3ODI3MzIxMzMsImp0aSI6IjAyMWQzYjZkMjgyYzRiOGI5YWRjOWMwZmI4YmE0YThjIiwidXNlcl9pZCI6ImU1NzM2Yzc1LTgzMmMtNGE5NS05N2ZiLTE1OTc3MjUzMzMwMyJ9.tJO0RCY4WsaAikhTdh2nDWVXGEO3IJr45fjjbJyuhXM