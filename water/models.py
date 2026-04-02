from django.db import models
from django.contrib.auth.models import User

class Section(models.Model):
    name = models.CharField(max_length=50)
    
    def __str__(self):
        return self.name

class WaterStatus(models.Model):
    section = models.OneToOneField(Section, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        status = "ON" if self.is_available else "OFF"
        return f"{self.section.name}: {status}"

class Resident(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.SET_NULL, null=True)
    phone = models.CharField(max_length=15, blank=True)
    
    def __str__(self):
        return self.user.username

class Queue(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    ticket_number = models.IntegerField()
    joined_at = models.DateTimeField(auto_now_add=True)
    is_served = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['joined_at']
    
    def __str__(self):
        return f"Ticket #{self.ticket_number} - {self.resident.user.username}"

class Proxy(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    
    def __str__(self):
        return f"{self.name} for {self.resident.user.username}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"