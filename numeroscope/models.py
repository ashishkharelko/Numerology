from django.db import models
from accounts.models import MyUser as User

class Numeroscope(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    username = models.CharField(max_length=150, default="Anonymous User")
    name = models.CharField(max_length=255, blank=True)
    dob = models.DateField()
    gender = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female')])
    mobile = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} - {self.name or 'No Name'} ({self.dob})"
    
    class Meta:
        unique_together = ('user', 'name', 'dob','gender')