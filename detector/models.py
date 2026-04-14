from django.db import models
from django.contrib.auth.models import User

class Prediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    result = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    confidence = models.FloatField(default=0)