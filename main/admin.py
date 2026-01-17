from django.contrib import admin
from main.models import Profile,Event,Booking,Feedback,EventRegistration,Notification

# Register your models here.
admin.site.register(Profile)
admin.site.register(Event)
admin.site.register(Booking)
admin.site.register(Feedback)
admin.site.register(EventRegistration)
admin.site.register(Notification)