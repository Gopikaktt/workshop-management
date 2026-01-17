from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile,Event,Feedback,EventRegistration

class RegisterForm(UserCreationForm):
    ROLE_CHOICES = [
        ('','Select Role'),
        ('user', 'User'),
        ('organizer', 'Organizer'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES,label='', widget=forms.Select(attrs={'class': 'form-control','placeholder': 'Select Role'}))
    password1 = forms.CharField(
        label='',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'})
    )
    password2 = forms.CharField(
        label='',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password'})
    )
    email = forms.EmailField(
        label='',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'})
    )
    username = forms.CharField(
        label='',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'})
    )
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role']
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            role = self.cleaned_data['role']
            Profile.objects.create(user=user, role=role)
        return user
    



class LoginForm(forms.Form):
    username = forms.CharField(
        label='',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'})
    )
    password = forms.CharField(
        label='',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'})
    )
    ROLE_CHOICES = [
         ('','Select Role'),
        ('user', 'User'),
        ('organizer', 'Organizer'),
    ]
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label='',
        widget=forms.Select(attrs={'class': 'form-control'})
    )



class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'time', 'location', 'fee', 'image','category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter event title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
           
            'fee': forms.NumberInput(attrs={'class': 'form-control'}),
        }




class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5, 'class': 'form-control'}),
            'comment': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }



class EventRegistrationForm(forms.ModelForm):
   
    class Meta:
        model = EventRegistration
        fields = ['full_name', 'email', 'phone', 'gender', 'city']
        widgets = {
            'gender': forms.RadioSelect
        }