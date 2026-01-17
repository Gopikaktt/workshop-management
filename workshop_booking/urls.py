"""
URL configuration for workshop_booking project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from main.views import RegisterView, LoginView, LogoutView, OrganizerDashboardView, UserHomeView,OrganizerProfileView,EditProfileView,EventCreateView,EventEditView,EventListView,EventDeleteView
from main import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/',admin.site.urls),
    path('',views.HomePageView.as_view(),name='home'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('organizer_dashboard', OrganizerDashboardView.as_view(), name='organizer_dashboard'),
    path('userhome/', UserHomeView.as_view(), name='user_home'),
    path('organizer/profile', OrganizerProfileView.as_view(), name='organizer_profile'),
    path('organizer/profile/edit/', EditProfileView.as_view(), name='edit_profile_organizer'),
    path('organizer/event/add/', EventCreateView.as_view(), name='add_event'),
    path('organizer/event/edit/<int:pk>/', EventEditView.as_view(), name='edit_event'),
    path('organizer/events/', EventListView.as_view(), name='event_manage'),
    path('organizer/event/delete/<int:pk>/', EventDeleteView.as_view(), name='delete_event'),
    path('organizer/view-users/',views.ViewUsersView.as_view(), name='view_users'),
    path('event/<int:event_id>/feedback/', views.SubmitFeedbackView.as_view(), name='submit_feedback'),
path('organizer/view-feedback/', views.ViewFeedbackView.as_view(), name='view_feedback'),
path('events/',views.EventListUserView.as_view(), name='user_event_list'),
path('event/<int:pk>/',views.EventDetailView.as_view(), name='event_detail'),
path('event/registered/<int:pk>/',views.RegisteredEventDetailView.as_view(), name='registered_event_detail'),

path('organizer/event/<int:pk>/',views.OrganizerEventDetailView.as_view(), name='organizer_event_detail'),

path("events/<int:event_id>/register/", views.RegisterEventView.as_view(), name="register_event"),
    path('my-registered-events/', views.MyRegistrationsView.as_view(), name='my_registered_events'),
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
    path('profile/edit/', views.UserEditProfileView.as_view(), name='edit_profile'),
    # path('cancel-registration/<int:registration_id>/', views.CancelRegistrationView.as_view(), name='cancel_registration'),
    path('my-feedback/', views.UserFeedbackView.as_view(), name='view_feedback_user'),
    path('payment/<int:registration_id>/', views.RazorpayCheckoutView.as_view(), name='razorpay_checkout'),
    path('payment-success/<int:event_id>/', views.PaymentSuccessView.as_view(), name='payment_success'),
    path("notifications/", views.NotificationListView.as_view(), name="notifications"),
    path('feedback/edit/<int:pk>/', views.EditFeedbackView.as_view(), name='edit_feedback'),
    path('feedback/delete/<int:pk>/', views.DeleteFeedbackView.as_view(), name='delete_feedback'),
    path("notification/delete/<int:pk>/", views.NotificationDelete.as_view(), name="notification_delete"),
    path("forget-password", views.ForgetPasswordView.as_view(), name="forget_password"),
    path('base',views.base.as_view(),name='base')
]




if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)