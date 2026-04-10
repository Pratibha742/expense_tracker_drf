from django.urls import path
from .views import RegisterView, LoginView, ChangePasswordView, ProfileUpdateView

urlpatterns = [
    path('register/',RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('change-password/', ChangePasswordView.as_view()),
    path('profile/', ProfileUpdateView.as_view()),
]
