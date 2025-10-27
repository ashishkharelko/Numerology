"""
1. Install WeasyPrint
Install weasyprint and its dependencies:

pip install weasyprint
Dependencies:

Windows: WeasyPrint requires GTK3 for rendering. Install the GTK3 runtime:
Download and install MSYS2 from msys2.org.
In the MSYS2 terminal, run:

pacman -S mingw-w64-x86_64-gtk3
Add C:\msys64\mingw64\bin to your system PATH (similar to MiKTeX setup).
Python Packages: WeasyPrint may require additional packages like cairo, pango, and gdk-pixbuf. These are typically installed automatically with pip install weasyprint, but if errors occur, install them manually via MSYS2:

pacman -S mingw-w64-x86_64-cairo mingw-w64-x86_64-pango mingw-w64-x86_64-gdk-pixbuf2

Verify installation:

python -c "import weasyprint; print(weasyprint.__version__)"
"""


import os
import subprocess
from datetime import datetime
from weasyprint import HTML, CSS
from django.conf import settings
from django.http import HttpResponse
from django.http import JsonResponse    
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm,  PasswordChangeForm, PasswordResetForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .forms import UserRegistrationForm, ResetPasswordForm, CustomAuthenticationForm
from .models import MyUser
from random import choice
import logging
# from hrapp.models import Employee
from django.templatetags.static import static
from django.contrib.staticfiles.storage import staticfiles_storage
from django.contrib.staticfiles import finders
from django.template.loader import render_to_string
logger = logging.getLogger(__name__)

# Login View
# def login_view(request):
#     if request.user.is_authenticated:
#         return redirect('employee_list')
#     if request.method == "POST":
#         form = CustomAuthenticationForm(request, data=request.POST)
#         if form.is_valid():
#             user = form.get_user()
#             login(request, user)
#             return redirect('employee_list')
#     else:
#         form = CustomAuthenticationForm()
#     return render(request, 'accounts/login.html', {'form': form})
def login_view(request):
    if request.user.is_authenticated:
        return redirect('greeting')  # Changed from 'employee_list' to 'greeting'

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            # Clear skip_greeting flag after successful login
            if 'skip_greeting' in request.session:
                del request.session['skip_greeting']
            return redirect('greeting')  # Changed from 'employee_list' to 'greeting'
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

# Logout View
def logout_view(request):
    logout(request)
    return redirect('login')

# User Registration View
def register_user(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = MyUser.objects.create_user(
                empcode=form.cleaned_data['empcode'],
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                dob=form.cleaned_data['dob'],
                doj=form.cleaned_data['doj'],
                password=form.cleaned_data['password']
            )
            messages.success(request, "User created successfully!")
            return redirect("login")  # Redirect to login page
    else:
        form = UserRegistrationForm()
    
    return render(request, "accounts/register.html", {"form": form})


def greeting_view(request):
    try:
        # today = timezone.now().date()
        # logger.debug(f"Checking greetings for date: {today}")

        # Try to get the client-side date from the query parameter
        date_str = request.GET.get('date')  # e.g., '2025-07-30'
        if date_str:
            try:
                # Parse the client-side date (expected format: YYYY-MM-DD)
                today = datetime.strptime(date_str, '%Y-%m-%d').date()
                logger.debug(f"Using client-side date: {today}")
            except ValueError:
                logger.warning(f"Invalid date format provided: {date_str}, falling back to server date")
                today = timezone.now().date()
        else:
            # Fallback to server-side date if no client date is provided
            today = timezone.now().date()
            logger.debug(f"No client-side date provided, using server date: {today}")
        greetings = []

        # Find users with DOB matching today
        birthday_users = MyUser.objects.filter(
            dob__day=today.day,
            dob__month=today.month
        )
        logger.debug(f"Found {birthday_users.count()} birthday users: {[user.empcode for user in birthday_users]}")

        # Find users with DOM matching today
        anniversary_users = MyUser.objects.filter(
            employee__dom__day=today.day,
            employee__dom__month=today.month
        )
        logger.debug(f"Found {anniversary_users.count()} anniversary users: {[user.empcode for user in anniversary_users]}")

        # Collect all greetings
        for user in birthday_users:
            photo_url = ''
            try:
                if user.employee and user.employee.photo:
                    photo_url = user.employee.photo.url
                logger.debug(f"Birthday user {user.empcode} photo: {photo_url}")
            except Employee.DoesNotExist:
                logger.warning(f"No Employee record for birthday user {user.empcode}")
            greetings.append({
                'empcode': user.empcode,
                'name': user.name,
                'greeting_type': 'birthday',
                'photo_url': photo_url,
                'card_url': f"/accounts/card-pdf/{user.empcode}/birthday/"
            })

        for user in anniversary_users:
            # Avoid duplicate greetings if user has both DOB and DOM today
            if not any(g['name'] == user.name for g in greetings):
                photo_url = ''
                try:
                    if user.employee and user.employee.photo:
                        photo_url = user.employee.photo.url
                    logger.debug(f"Anniversary user {user.empcode} photo: {photo_url}")
                except Employee.DoesNotExist:
                    logger.warning(f"No Employee record for anniversary user {user.empcode}")
                greetings.append({
                    'empcode': user.empcode,
                    'name': user.name,
                    'greeting_type': 'anniversary',
                    'photo_url': photo_url,
                    'card_url': f"/accounts/card-pdf/{user.empcode}/anniversary/"
                })

        context = {'greetings': greetings}
        if not greetings:
            # Fetch all employees for the modal
            employees = MyUser.objects.all().order_by('name')
            context['employees'] = employees
            logger.debug(f"No greetings found, rendering modal with {employees.count()} employees")
        else:
            logger.debug(f"Rendering {len(greetings)} greeting cards")

        return render(request, 'accounts/greeting_card.html', context)
    except Exception as e:
        logger.error(f"Error in greeting_view: {str(e)}", exc_info=True)
        context = {'greetings': [], 'error': str(e), 'employees': MyUser.objects.all().order_by('name')}
        return render(request, 'accounts/greeting_card.html', context)

# Password Change View
@login_required
def password_change(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your password was changed successfully!')
            return redirect('employee_list')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/password_change.html', {'form': form})

# Password Reset View
def password_reset(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            form.save(request=request)
            messages.success(request, 'Password reset link sent to your email.')
            return redirect('login')
    else:
        form = PasswordResetForm()
    return render(request, 'accounts/password_reset.html', {'form': form})

def reset_password_view(request):
    if request.method == "POST":
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            empcode = form.cleaned_data["empcode"]
            user = get_object_or_404(MyUser, empcode=empcode)
            user.set_password(form.cleaned_data["new_password"])
            user.save()
            messages.success(request, f"Password for Employee {empcode} has been reset successfully!")
            return redirect("admin_dashboard")  # Redirect to admin dashboard
    else:
        form = ResetPasswordForm()

    return render(request, "accounts/reset_password.html", {"form": form})

def get_user_by_empcode(request):
    user_id = request.GET.get('empcode')
    if user_id:
        try:
            user = MyUser.objects.get(pk=user_id)
            return JsonResponse({
                'empcode': user.empcode,
                'name': user.name,
                'email': user.email,
                'dob': user.dob.strftime('%Y-%m-%d'),
                'doj': user.doj.strftime('%Y-%m-%d'),
            })
        except MyUser.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=404)
    return JsonResponse({'error': 'user_id required'}, status=400)

# Generate Card PDF
def card_pdf_view(request, empcode, greeting_type):
    try:
        user = MyUser.objects.get(empcode=empcode)
        photo_path = os.path.join(settings.MEDIA_ROOT, str(user.employee.photo)) if user.employee and user.employee.photo else finders.find('img/default_profile.png')
        logo_path = finders.find('img/logo.svg')
        if greeting_type=='birthday':
            background_path = finders.find('img/b_background.jpg')
        else:
            background_path = finders.find('img/a_background.jpg')

        # Log file paths for debugging
        logger.debug(f"photo_path: {photo_path}")
        logger.debug(f"logo_path: {logo_path}")
        logger.debug(f"background_path: {background_path}")

        # Verify file existence
        for path in [photo_path, logo_path, background_path]:
            if not path or not os.path.exists(path):
                logger.error(f"File not found: {path}")
                return HttpResponse(f"Error: File not found: {path}", status=500)

        context = {
            'name': user.name,
            'ocassion_date':user.dob.strftime('%d %B') if greeting_type == 'birthday' else user.employee.dom.strftime('%d %B'),
            'greeting_type': greeting_type,
            'photo_url': user.employee.photo.url if user.employee and user.employee.photo else '/static/img/default_profile.png',
            'logo_url': '/static/img/logo.svg',
            'background_path': background_path,
            'message': (
                f"\n\nHappy Birthday from Saharayn Forum! Your presence lights up our team, and we’re grateful for your energy and dedication. May this year bring you joy, success, and good health. Celebrate this special day with love and laughter, knowing you’re valued here. Here’s to a fantastic year ahead!\n\n"
                # f"Dear {user.name},\n\nHappy Birthday from Saharayn Forum! Your presence lights up our team, and we’re grateful for your energy and dedication. May this year bring you joy, success, and good health. Celebrate this special day with love and laughter, knowing you’re valued here. Here’s to a fantastic year ahead!\n\n"
                if greeting_type == 'birthday' else
                f"\n\nWishing you a very Happy Wedding Anniversary! May your journey together with your \"Better Half\" continue to be filled with love, happiness, and mutual respect. Your commitment and dedication, both at home and at work, are truly admirable. On this special occasion, we celebrate the wonderful bond you share and extend our warmest wishes for many more years of joy and togetherness.\n\n"
                # f"Dear {user.name},\n\nWishing you a very Happy Wedding Anniversary! May your journey together continue to be filled with love, happiness, and mutual respect. Your commitment and dedication, both at home and at work, are truly admirable. On this special occasion, we celebrate the wonderful bond you share and extend our warmest wishes for many more years of joy and togetherness.\n\n"
            )
        }

        # Render HTML template for PDF
        html_content = render_to_string('accounts/card_pdf.html', context)
        if greeting_type != 'birthday':
            border_color = "#622F22"  # Birthday border color
        else:
            border_color = "#ffbf00"
        # Preprocess CSS string with background path
        background_path_url = f"file:///{background_path.replace('\\', '/')}"
        css_string = f'''
            @page {{
                size: A4;
                margin: 0;
                border: 5mm solid {border_color};
            }}
            body {{
                background-image: url("{background_path_url}");
                background-size: cover;
                background-repeat: no-repeat;
                background-position: center;
                font-family: Arial, sans-serif;
                opacity: 0.8; /* Adjust for readability */
            }}
        '''
        # logger.debug(f"CSS string: {css_string}")

        # Generate PDF using WeasyPrint
        html = HTML(string=html_content, base_url=request.build_absolute_uri('/'))
        pdf = html.write_pdf(stylesheets=[
            CSS(string=css_string)
        ])

        # Serve the PDF
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename=card_{empcode}.pdf'
        return response
    except MyUser.DoesNotExist:
        logger.error(f"User with empcode {empcode} not found")
        return HttpResponse(f"Error: User with empcode {empcode} not found", status=404)
    except Exception as e:
        logger.error(f"Error generating PDF for {empcode}: {str(e)}", exc_info=True)
        return HttpResponse(f"Error generating PDF: {str(e)}", status=500)