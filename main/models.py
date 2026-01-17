# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('organizer', 'Organizer'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')

    def _str_(self):
        return f"{self.user.username} - {self.role}"
    

class Event(models.Model):
    image=models.ImageField(upload_to='event_images',blank=True,null=True)
    organizer = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    CATEGORY_CHOICES = [
        ('technology', 'Technology'),
        ('business', 'Business'),
        ('art', 'Art'),
        ('career', 'Career'),
        ('health', 'Health'),
        ('finance', 'Finance'),
    ]
   
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='technology')

    description = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    location = models.CharField(max_length=100)

    fee = models.IntegerField(default=0)


    def _str_(self):
        return self.title
    

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    booked_on = models.DateTimeField(auto_now_add=True)



class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey('Event', on_delete=models.CASCADE)
    rating = models.IntegerField(default=0)  # 1 to 5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return f"{self.user.username} - {self.event.title} ({self.rating})"
    

# models.py
class EventRegistration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    gender_choices = [
        ('Male','Male'),
        ('Female','Female'),
        ('Other','Other')
    ]
    gender = models.CharField(max_length=10, choices=gender_choices)
    city = models.CharField(max_length=100)
    registered_at = models.DateTimeField(auto_now_add=True)
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    payment_status = models.CharField(max_length=10, default='pending')  # pending / paid
    class Meta:
        unique_together = ('user', 'event')


class Notification(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('organizer', 'Organizer'),
        ('all', 'All'),  # optional: broadcast to everyone
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications", null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return f"{self.role} - {self.message}"
    

def send_notification(user=None, role='user', message=""):
    Notification.objects.create(
        user=user,      # optional: specific user
        role=role,      # who should see this notification: 'user', 'organizer', or 'all'
        message=message # the notification message
    )