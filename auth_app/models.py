from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
#from auth_app.validators import name_validator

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
