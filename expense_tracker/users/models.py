from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    username = models.CharField(max_length=150, unique=True)  # ✅ keep this
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    currency = models.CharField(max_length=10, default='INR')
    timezone = models.CharField(max_length=50, default='Asia/Kolkata')
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    

    


