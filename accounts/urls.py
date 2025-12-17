from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.views.auth_views import ClerkLoginView, MeView

urlpatterns = [
    path("clerk/login/", ClerkLoginView.as_view()),
    path("token/refresh/", TokenRefreshView.as_view()),
    path("me/", MeView.as_view()),
]