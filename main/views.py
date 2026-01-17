from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.views import View
from django.contrib.auth.models import User
from .models import Profile
from .forms import RegisterForm,LoginForm,EventForm,FeedbackForm,EventRegistrationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin
from main.models import Event,Booking,Feedback,EventRegistration,Notification,send_notification
from django.views.generic import ListView,TemplateView
import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse, HttpResponse
import json
from django.core.mail import send_mail
from django.db.models import Q
from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.views.generic import DeleteView



class RegisterView(View):
    def get(self, request):
        form = RegisterForm()
        return render(request, 'register.html', {'form': form})
    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # password = form.cleaned_data['password']
            # user.set_password(password)
            # user.save()
            # role = form.cleaned_data.get('role')
            # Profile.objects.create(user=user, role=role)
            messages.success(request,"Registration Successfull!")
            return redirect('login')
       
        return render(request,'register.html',{'form':form})
        

class LoginView(View):
    def get(self, request):
        form = LoginForm()
        next_url = request.GET.get('next','')
        return render(request, 'login.html', {'form': form, 'next': next_url})

    def post(self, request):
        form = LoginForm(request.POST)
        next_url = request.POST.get('next')  # hidden field from template

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            role = form.cleaned_data['role']

            user = authenticate(request, username=username, password=password)
            if user:
                profile = Profile.objects.filter(user=user, role=role).first()
                if profile:
                    login(request, user)
                    messages.success(request, "Login Successful!")

                    # Redirect to the original page if next exists
                    if next_url:
                        return redirect(next_url)

                    # Otherwise default redirects
                    if role == 'organizer':
                        return redirect('organizer_dashboard')
                    else:
                        return redirect('user_home')
                else:
                    messages.error(request, "Incorrect role selected.")
            else:
                messages.error(request, "Invalid username or password.")

        return render(request, 'login.html', {'form': form, 'next': next_url})
    


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('login')


class UserHomeView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        # Example features you may need
        total_bookings = Booking.objects.filter(user=user).count() if Booking.objects.filter(user=user).exists() else 0
        context = {
            'total_bookings': total_bookings,
        }
        return render(request, 'user/user_home.html', context)
    

    
class OrganizerDashboardView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('login')
        return render(request, 'organizer_home.html')
    

@method_decorator(login_required, name='dispatch')
class OrganizerProfileView(View):
    def get(self, request):
        profile = request.user.profile
        return render(request, 'organizer_profile.html', {'profile': profile})


@method_decorator(login_required, name='dispatch')
class EditProfileView(View):
    def get(self, request):
        profile = request.user.profile
        return render(request, 'organizer/edit_profile.html', {'profile': profile})
    def post(self, request):
        user = request.user
        profile = user.profile
        username = request.POST.get('username')
        email = request.POST.get('email')
        user.username = username
        user.email = email
        user.save()
        return redirect('organizer_profile')
    

class EventCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = EventForm()
        return render(request, 'event_form.html', {'form': form})
    def post(self, request):
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            send_notification(
                user=None,  # Broadcast to all users
                role='user',  # Visible to users only
                message=f"New workshop added: '{event.title}'"
            )

            # Success message
            messages.success(request, f"Event '{event.title}' created successfully! Users have been notified.")
            return redirect('event_manage')
        return render(request, 'event_form.html', {'form': form})


class EventEditView(LoginRequiredMixin, View):
    def get(self, request, pk):
        event = Event.objects.get(id=pk)
        form = EventForm(instance=event)
        return render(request, 'event_form.html', {'form': form})
    def post(self, request, pk):
        event = Event.objects.get(id=pk)
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            return redirect('event_manage')
        return render(request, 'event_form.html', {'form': form})
    

class EventListView(LoginRequiredMixin, View):
    def get(self, request):
        events = Event.objects.filter(organizer=request.user)
        return render(request, 'event_manage.html', {'events': events})
    

class EventDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        event = Event.objects.get(id=pk)
        event.delete()
        return redirect('event_manage')
    
class ViewUsersView(LoginRequiredMixin, View):
    def get(self, request):
        registrations = EventRegistration.objects.filter(event__organizer=request.user)
        return render(request, 'view_users.html', {'registrations': registrations})
    

class SubmitFeedbackView(LoginRequiredMixin, View):
    def get(self, request, event_id):
        form = FeedbackForm()
        event = Event.objects.get(id=event_id)
        return render(request, 'user/submit_feedback.html', {'form': form, 'event': event})
    def post(self, request, event_id):
        event = Event.objects.get(id=event_id)
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.event = event
            feedback.save()
            messages.success(request, "Thank you for your feedback!")
            return redirect('user_home')
        return render(request, 'submit_feedback.html', {'form': form, 'event': event})
    

class ViewFeedbackView(LoginRequiredMixin, View):
    def get(self, request):
        feedbacks = Feedback.objects.filter(event__organizer=request.user)
        return render(request, 'organizer/view_feedback.html', {'feedbacks': feedbacks})
    

class EventListUserView(View):
    def get(self, request):
        category = request.GET.get('category')
        if category:
            events = Event.objects.filter(category=category).order_by('-date')
        else:
            events = Event.objects.all().order_by('-date')
        return render(request, 'user/event_list_user.html', {'events': events})
    

class EventDetailView(View):
    def get(self, request, pk):
        event = get_object_or_404(Event,pk=pk)
        return render(request, 'user/event_detail.html', {'event': event})
    
class RegisteredEventDetailView(View):
     def get(self, request, pk):
        event = get_object_or_404(Event,pk=pk)
        return render(request, 'user/registered_event_detail.html', {'event': event})
    

class OrganizerEventDetailView(View):
    def get(self, request, pk):
        event = get_object_or_404(Event,pk=pk)
        return render(request, 'organizer/event_detail.html', {'event': event})
    


    

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib import messages
from .models import Event, EventRegistration
from .forms import EventRegistrationForm
from main.models import send_notification

class RegisterEventView(LoginRequiredMixin, View):
    login_url = '/login/'          # Where to redirect if not logged in
    redirect_field_name = 'next'   # GET param used to store the original URL

    def get(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)

        # Prevent duplicate registration
        if EventRegistration.objects.filter(user=request.user, event=event).exists():
            messages.info(request, "You already registered for this event.")
            return redirect('event_detail', pk=event.id)

        initial_data = {
            'full_name': f"{request.user.first_name} {request.user.last_name}",
            'email': request.user.email
        }
        form = EventRegistrationForm(initial=initial_data)
        return render(request, 'user/register_event_form.html', {'form': form, 'event': event})

    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)
        form = EventRegistrationForm(request.POST)

        if form.is_valid():
            registration = form.save(commit=False)
            registration.user = request.user
            registration.event = event
            registration.payment_mode = "online"
            registration.payment_status = "pending"
            registration.save()

            # -----------------------------
            # ✅ EMAIL TO USER
            # -----------------------------
            send_mail(
                subject="Workshop Registration Successful",
                message=f"Hi {request.user.username},\n\n"
                        f"You have successfully registered for the workshop:\n\n"
                        f"Title: {event.title}\n"
                        f"Date: {event.date}\n"
                        f"Time: {event.time}\n"
                        f"Location: {event.location}\n\n"
                        f"Thank you for registering!",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[request.user.email],
                fail_silently=False,
            )

            # -----------------------------
            # ✅ EMAIL TO ORGANIZER
            # -----------------------------
            send_mail(
                subject="New Workshop Booking",
                message=f"Hello {event.organizer.username},\n\n"
                        f"{request.user.username} has booked your workshop:\n\n"
                        f"Title: {event.title}\n"
                        f"Date: {event.date}\n"
                        f"Time: {event.time}\n\n"
                        f"Check your organizer dashboard for more details.",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[event.organizer.email],
                fail_silently=False,
            )

            send_notification(
                user=None,
                role='organizer',
                message=f"{request.user.username} has registered for your workshop '{event.title}'")
            
            

            # -----------------------------
            # Redirect to Razorpay
            # -----------------------------
            return redirect('razorpay_checkout', registration_id=registration.id)

        return render(request, 'user/register_event_form.html', {'form': form, 'event': event})

class MyRegistrationsView(LoginRequiredMixin, ListView):
    model = EventRegistration
    template_name = 'user/my_registered_events.html'
    context_object_name = 'registrations'
    def get_queryset(self):
        # Return only registrations of the logged-in user
        return EventRegistration.objects.filter(user=self.request.user).select_related('event')
    

class UserProfileView(LoginRequiredMixin, View):
    template_name = 'user/user_profile.html'
    def get(self, request):
        # request.user and request.user.profile are available
        context = {
            'user': request.user,
        }
        return render(request, self.template_name, context)
    

class UserEditProfileView(LoginRequiredMixin, View):
    template_name = 'user/edit_profile.html'
    def get(self, request):
        context = {'user': request.user}
        return render(request, self.template_name, context)
    def post(self, request):
        user = request.user
        username = request.POST.get('username')
        email = request.POST.get('email')
        # Update user fields
        user.username = username
        user.email = email
        user.save()
        return redirect('user_profile')  # redirect back to profile page
    

# class CancelRegistrationView(LoginRequiredMixin, View):
#     def post(self, request, registration_id):
#         registration = get_object_or_404(EventRegistration, id=registration_id, user=request.user)
#         registration.delete()
#         messages.success(request, "Your registration has been cancelled successfully.")
#         return redirect('my_registered_events')
    

class RazorpayCheckoutView(LoginRequiredMixin, View):
    def get(self, request, registration_id):
        registration = get_object_or_404(EventRegistration, id=registration_id, user=request.user)
        event_fee = registration.event.fee * 100  # Razorpay expects amount in paise
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        payment_order = client.order.create({
            "amount": event_fee,
            "currency": "INR",
            "payment_capture": 1
        })
        # Save order ID to the registration for reference
        registration.payment_id = payment_order['id']
        registration.save()
        context = {
            'registration': registration,
            'payment_order': payment_order,
            'RAZORPAY_KEY_ID': settings.RAZORPAY_KEY_ID
        }
        return render(request, 'user/razorpay_checkout.html', context)
    


# @method_decorator(csrf_exempt, name='dispatch')
# class RazorpayPaymentSuccessView(View):
#     def post(self, request, *args, **kwargs):
#         try:
#             data = json.loads(request.body)
#             order_id = data.get('razorpay_order_id')
#             payment_id = data.get('razorpay_payment_id')
#             signature = data.get('razorpay_signature')
#             registration = EventRegistration.objects.filter(payment_id=order_id).first()
#             if registration:
#                 registration.payment_status = 'paid'
#                 registration.save()
#                 return JsonResponse({'status': 'success', 'message': 'Payment successful'})
#             else:
#                 return JsonResponse({'status': 'error', 'message': 'Registration not found'}, status=404)
#         except Exception as e:
#             return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
        
class UserFeedbackView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('login')
        # Get feedback submitted BY THE USER
        feedbacks = Feedback.objects.filter(user=request.user).select_related('event')
        return render(request, 'user/feedback_list.html', {
            'feedbacks': feedbacks
        })
    

class EditFeedbackView(LoginRequiredMixin, UpdateView):
    model = Feedback
    fields = ['rating', 'comment']  # Assuming these are your feedback fields
    template_name = 'user/edit_feedback.html'
    def get_queryset(self):
        # Only allow the user who submitted the feedback to edit it
        return Feedback.objects.filter(user=self.request.user)
    def get_success_url(self):
        messages.success(self.request, "Feedback updated successfully!")
        return reverse_lazy('view_feedback_user')
    

class DeleteFeedbackView(LoginRequiredMixin, DeleteView):
    model = Feedback
    template_name = 'user/delete_feedback.html'
    def get_queryset(self):
        # Only allow the user who submitted the feedback to delete it
        return Feedback.objects.filter(user=self.request.user)
    def get_success_url(self):
        messages.success(self.request, "Feedback deleted successfully!")
        return reverse_lazy('view_feedback_user')
    

class PaymentSuccessView(View):
    def get(self, request, event_id):
        payment_id=request.GET.get("payment_id")
        event = get_object_or_404(Event, id=event_id)
        # Send confirmation email
     
        registration = EventRegistration.objects.filter(event=event).last()

        # Send confirmation email
        send_mail(
            subject=f"Payment Successful - {event.title}",
            message=f"Hi {registration.full_name},\n\n"
                    f"Your payment is successful.\n"
                    f"Event: {event.title}\n"
                    f"Amount: ₹{event.fee}\n"
                    f"Payment ID: {payment_id}\n\n"
                    f"Thank you!",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[registration.email],
            fail_silently=False,
        )
        messages.success(request, "Registration Completed Successfully!")
        return render(request, "user/payment_success.html",{"event":event,"payment_id":payment_id})
    

class NotificationListView(LoginRequiredMixin, ListView):
    model = Notification
    template_name = "notifications.html"
    context_object_name = "notifications"
    def get_queryset(self):
        user = self.request.user
        # Get notifications for this user OR notifications for their role OR system-wide ('all')
        return Notification.objects.filter(
            Q(user=user) | Q(role=user.profile.role,user__isnull=True) | Q(role='all')
        ).order_by('-created_at')
    def get(self, request, *args, **kwargs):
        # Mark fetched notifications as read
        self.get_queryset().update(is_read=True)
        return super().get(request, *args, **kwargs)
    

class NotificationDelete(View):
    def get(self, request, pk):
        notification = Notification.objects.get(pk=pk)
        notification.delete()
        return redirect('notifications')
    
class HomePageView(TemplateView):
    template_name="home.html"


class ForgetPasswordView(View):
    def get(self, request):
        return render(request, "forget_password.html")

    def post(self, request):
        username = request.POST.get("username")
        email = request.POST.get("email")
        new_psw = request.POST.get("password")
        confirm_psw = request.POST.get("password2")

        if new_psw != confirm_psw:
            messages.warning(request, "Passwords do not match!")
            return redirect("forget_password")

        try:
            user = User.objects.get(username=username, email=email)
            user.set_password(new_psw)
            user.save()

            messages.success(request, "Password changed successfully! You can now login.")
            return redirect("login")

        except User.DoesNotExist:
            messages.error(request, "User not found! Incorrect username or email.")
            return redirect("forget_password")
        

class base(View):
    def get(self,request):
        return render(request,'base.html')
    
