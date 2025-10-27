from django.urls import path
from .views import login_view, logout_view, register_user, password_change, password_reset,reset_password_view
from accounts.views import get_user_by_empcode,greeting_view,card_pdf_view
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_user, name='register_user'),
    path('password-change/', password_change, name='password_change'),
    path('password-reset/', password_reset, name='password_reset'),
    path('reset-password/', reset_password_view, name='reset_password'),
    path('get-user/', get_user_by_empcode, name='get_user_by_empcode'),
    path('', greeting_view, name='greeting'),
    path('card-pdf/<str:empcode>/<str:greeting_type>/', card_pdf_view, name='card_pdf'),
]
