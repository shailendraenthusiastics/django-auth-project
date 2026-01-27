from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import uuid


class State(models.Model):
    name = models.CharField(max_length=30)
    
    def __str__(self):
        return self.name

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=10)
    city = models.CharField(max_length=20, default="Jaipur")
    gender = models.CharField(max_length=10, default="Male")
    hobbies = models.CharField(max_length=255, default="Reading")
    address = models.TextField()
    pin_code = models.CharField(max_length=6, default="302001")
    profile_image = models.ImageField(upload_to='profile_images/', null=True, blank=True)
    
    state = models.ForeignKey(State, on_delete=models.CASCADE, null=True, blank=True)
    def __str__(self):
        return self.user.username


class PasswordResetToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=100, unique=True, default=uuid.uuid4)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    def is_valid(self):
        """Check if token is valid (not expired and not used)"""
        return not self.is_used and timezone.now() <= self.expires_at
    
    def get_time_remaining(self):
        """Get remaining time in seconds"""
        if not self.is_valid():
            return 0
        remaining = self.expires_at - timezone.now()
        return remaining.total_seconds()
    
    def __str__(self):
        return f"Reset token for {self.user.username}"
