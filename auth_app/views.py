from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from auth_app.middlewares import auth
from .middlewares import auth, guest
from django.conf import settings
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from django.contrib.auth import update_session_auth_hash
from .forms import UserUpdateForm, ProfileUpdateForm
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.core.mail import send_mail
from .models import Profile, State
from django.contrib.auth.models import User
import csv
from django.http import HttpResponse
import re
# Adjust the import path based on where validate_row is actually defined
from .utils.import_validators import validate_row
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .forms import ForgetPasswordForm, ResetPasswordForm
from .models import PasswordResetToken
from django.utils import timezone
from datetime import timedelta, datetime
import logging

logger = logging.getLogger(__name__)



@guest
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request,user)
            return redirect('dashboard')
        else:

            print("Form Errors:", form.errors)
    else:
        form = CustomUserCreationForm()
    return render(request, 'auth/register.html',{'form':form})

@guest
def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request,user)
            return redirect('dashboard')
    else:
        initial_data = {'username':'', 'password':''}
        form = CustomAuthenticationForm(request, initial=initial_data)
    return render(request, 'auth/login.html',{'form':form}) 

@auth
def dashboard_view(request):
    Profile.objects.get_or_create(user=request.user)
    profiles = Profile.objects.select_related('user', 'state').order_by('-user__date_joined')[:20]
    return render(request, 'dashboard.html', {'profiles': profiles})

@auth
def charts_view(request):
    # Gender-wise count for pie chart
    from django.db.models import Count
    gender_data = Profile.objects.values('gender').annotate(count=Count('gender'))
    gender_labels = [item['gender'] for item in gender_data]
    gender_counts = [item['count'] for item in gender_data]

    # Totals for summary cards
    total_users = Profile.objects.count()
    male_count = Profile.objects.filter(gender__iexact='male').count()
    female_count = Profile.objects.filter(gender__iexact='female').count()
    other_count = total_users - male_count - female_count
    
    # City-wise count for bar chart
    city_data = Profile.objects.values('city').annotate(count=Count('city')).order_by('-count')
    city_labels = [item['city'] for item in city_data]
    city_counts = [item['count'] for item in city_data]
    
    # State-wise user count for line chart
    from .models import State
    state_data = State.objects.annotate(user_count=Count('profile')).order_by('name')
    state_labels = [state.name for state in state_data]
    state_user_counts = [state.user_count for state in state_data]
    
    context = {
        'gender_labels': gender_labels,
        'gender_counts': gender_counts,
        'city_labels': city_labels,
        'city_counts': city_counts,
        'state_labels': state_labels,
        'state_user_counts': state_user_counts,
        'total_users': total_users,
        'male_count': male_count,
        'female_count': female_count,
        'other_count': other_count,
    }
    
    return render(request, 'charts.html', context)

def logout_view(request):
    logout(request)
    return redirect('login')


@auth
def edit_profile(request):
    user = request.user

    
    profile, created = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()

            profile = profile_form.save(commit=False)
            profile.user = user
            profile.hobbies = ", ".join(
                profile_form.cleaned_data.get('hobbies', [])
            )
            
            if profile_form.cleaned_data.get('profile_image'):
                profile.profile_image = profile_form.cleaned_data.get('profile_image')
            profile.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('dashboard')

    else:
        user_form = UserUpdateForm(instance=user)
        profile_form = ProfileUpdateForm(
            instance=profile,
            initial={
                'hobbies': profile.hobbies.split(', ')
                if profile.hobbies else []
            }
        )

    print("EDIT PROFILE VIEW HIT:", request.method)
    return render(request, 'auth/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })
@auth
def delete_account(request):
    if request.method == "POST":
        user = request.user
        logout(request)    
        user.delete()       
        return redirect('login')

    return render(request, 'auth/delete_account.html')
'''@auth
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  
            messages.success(request, 'Your password was successfully updated!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'auth/change_password.html', {
        'form': form
    })'''
@auth
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()

            update_session_auth_hash(request, user)
            send_mail(
                subject='Password Changed Successfully',
                message=(
                    f"Hello {user.first_name},\n\n"
                    "Your account password has been successfully changed.\n\n"
                    "If you did not make this change, please contact support immediately.\n\n"
                    "Regards,\n"
                    "Your Application Team"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

            messages.success(
                request,
                "Your password has been successfully changed."
            )

            return redirect('dashboard')

    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'auth/change_password.html', {'form': form})


@auth
def user_edit(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    profile, _ = Profile.objects.get_or_create(user=target_user)

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=target_user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_instance = profile_form.save(commit=False)
            profile_instance.user = target_user
            profile_instance.hobbies = ", ".join(profile_form.cleaned_data.get('hobbies', []))
            if profile_form.cleaned_data.get('profile_image'):
                profile_instance.profile_image = profile_form.cleaned_data.get('profile_image')
            profile_instance.save()
            messages.success(request, "User updated successfully.")
            return redirect('dashboard')
    else:
        user_form = UserUpdateForm(instance=target_user)
        profile_form = ProfileUpdateForm(
            instance=profile,
            initial={
                'hobbies': profile.hobbies.split(', ') if profile.hobbies else []
            }
        )

    return render(
        request,
        'auth/edit_user.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'target_user': target_user,
        }
    )


@auth
def user_delete(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)

    if request.method == "POST":
        target_user.delete()
        messages.success(request, "User deleted successfully.")
        return redirect('dashboard')

    return render(request, 'auth/delete_user.html', {'target_user': target_user})


@auth
def user_view(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    profile, _ = Profile.objects.get_or_create(user=target_user)
    
    return render(request, 'auth/view_user.html', {
        'target_user': target_user,
        'profile': profile
    })


@auth
def user_change_password(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    
    if request.method == 'POST':
        form = PasswordChangeForm(target_user, request.POST)
        
        if form.is_valid():
            user = form.save()
            
            # Send email notification
            send_mail(
                subject='Password Changed Successfully',
                message=(
                    f"Hello {user.first_name},\n\n"
                    "Your account password has been successfully changed by an administrator.\n\n"
                    "If you did not request this change, please contact support immediately.\n\n"
                    "Regards,\n"
                    "Your Application Team"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            
            messages.success(request, f"Password for {target_user.username} has been successfully changed.")
            return redirect('user_view', user_id=user_id)
    else:
        form = PasswordChangeForm(target_user)
    
    return render(request, 'auth/user_change_password.html', {
        'form': form,
        'target_user': target_user
    })

@auth
def export_users(request):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="user_{timestamp}.csv"'
    writer = csv.writer(response)

    
    def format_address(profile):
        
        addr = getattr(profile, 'address', None)
        if addr:
            return addr
        parts = []
        for attr in ['address_line1', 'address_line2']:
            val = getattr(profile, attr, None)
            if val:
                parts.append(val)
        if profile.city:
            parts.append(profile.city)
        if profile.state:
            parts.append(profile.state.name)
        if profile.pin_code:
            parts.append(str(profile.pin_code))
        return ', '.join(parts)

    
    writer.writerow([
        'username', 'first_name', 'last_name', 'email', 'phone', 'address', 
        'city', 'state', 'gender', 'pin_code', 'hobbies'
    ])

    qs = Profile.objects.select_related('user', 'state')
    for profile in qs:
        writer.writerow([
            profile.user.username,
            profile.user.first_name,
            profile.user.last_name,
            profile.user.email,
            profile.phone,
            format_address(profile),
            profile.city,
            profile.state.name if profile.state else '',
            profile.gender,
            profile.pin_code,
            profile.hobbies,
        ])
    return response

@auth
def import_users(request):
    if request.method != "POST":
        messages.error(request, "Please upload a CSV file.")
        return redirect('dashboard')

    file = request.FILES.get('file')
    if not file:
        messages.error(request, "No file uploaded.")
        return redirect('dashboard')

    if not file.name.lower().endswith('.csv'):
        messages.error(request, "Please upload a valid CSV file. Only .csv files are allowed.")
        return redirect('dashboard')

    if file.content_type and file.content_type != 'text/csv':
        messages.error(request, "Invalid file type. Please upload a CSV file.")
        return redirect('dashboard')

    decoded = file.read().decode('utf-8', errors='ignore').splitlines()
    reader = csv.DictReader(decoded)

    gender_field = CustomUserCreationForm().fields.get('gender')
    gender_choice_map = {}
    if gender_field:
        for val, _label in gender_field.choices:
            if val == '':
                continue
            gender_choice_map[str(val).lower()] = val

    import_results = []
    processed = 0
    total_rows = 0
    seen_usernames = set()

    
    def check_spacing(field_name, value, errors):
        if value is None:
            return
        if value != value.strip():
            errors.append(f"{field_name}: Leading/trailing spaces are not allowed.")
        if re.search(r" {2,}", value):
            errors.append(f"{field_name}: Multiple consecutive spaces are not allowed.")

    def validate_phone(phone, errors):
        if not phone:
            return
        if not re.fullmatch(r'[6-9]\d{9}', phone):
            errors.append("phone: Must be 10 digits and start with 6, 7, 8, or 9.")
            return
        
        if re.search(r'(\d)\1{3}', phone):
            errors.append("phone: Must not contain four identical consecutive digits ")

    for index, raw_row in enumerate(reader, start=2):  # header = row 1
        row = {k: (v or '').strip() for k, v in raw_row.items()}
        if not any(row.values()):
            continue

        total_rows += 1
        username = row.get('username') or ''
        email = row.get('email') or ''
        row_errors = []

        # Validate username
        if not username:
            row_errors.append("username: This field is required.")
        else:
            # Check if username already exists in CSV (in current session)
            if username in seen_usernames:
                row_errors.append("username: User already registered.")
            # Check if username already exists in database
            elif User.objects.filter(username=username).exists():
                row_errors.append("username: User already registered.")
        
        # Validate email
        if not email:
            row_errors.append("email: This field is required.")
        else:
            # Check if email already exists in database
            if User.objects.filter(email=email).exists():
                row_errors.append("email: Email already registered.")

        # Validate first name and last name
        first_name = row.get('first_name', '')
        last_name = row.get('last_name', '')
        if not first_name:
            row_errors.append("first_name: This field is required.")
        if not last_name:
            row_errors.append("last_name: This field is required.")

        # Check spacing for all fields
        check_spacing("first_name", first_name, row_errors)
        check_spacing("last_name", last_name, row_errors)
        check_spacing("address", row.get('address', ''), row_errors)
        check_spacing("city", row.get('city', ''), row_errors)

        # Validate phone
        phone = row.get('phone', '')
        if phone:
            validate_phone(phone, row_errors)

        # Validate city
        city = row.get('city', '')
        if not city:
            row_errors.append("city: This field is required.")

        # Validate pin code
        pin_code = row.get('pin_code', '')
        if not pin_code:
            row_errors.append("pin_code: This field is required.")
        elif not pin_code.isdigit() or len(pin_code) != 6:
            row_errors.append("pin_code: Must be exactly 6 digits.")

        # Validate state
        state_obj = None
        state_name = row.get('state', '')
        if not state_name:
            row_errors.append("state: This field is required.")
        else:
            state_obj = State.objects.filter(name__iexact=state_name).first()
            if not state_obj:
                row_errors.append(f"state: State '{state_name}' not found.")

        # Validate gender
        gender_raw = row.get('gender', '')
        gender_val = gender_choice_map.get(gender_raw.lower(), '') if gender_raw else ''
        if not gender_raw:
            row_errors.append("gender: This field is required.")
        elif not gender_val:
            row_errors.append(f"gender: '{gender_raw}' is not a valid choice.")

        # If there are validation errors, record them and continue to next row
        if row_errors:
            import_results.append({
                'row_number': index,
                'username': username if username else 'N/A',
                'status': 'error',
                'errors': row_errors
            })
            continue

        # Add username to seen_usernames only if no errors
        if username:
            seen_usernames.add(username)

        temp_pwd = 'Temp@1234'
        form_data = {
            'username': username,
            'email': email,
            'first_name': first_name,
            'last_name': last_name,
            'phone': phone,
            'city': city,
            'state': state_obj.pk if state_obj else '',
            'address': row.get('address', ''),
            'gender': gender_val,
            'pin_code': pin_code,
            'hobbies': [h.strip() for h in (row.get('hobbies') or '').split(',') if h.strip()],
            'password1': temp_pwd,
            'password2': temp_pwd,
        }

        form = CustomUserCreationForm(form_data)

        if form.is_valid():
            try:
                user = form.save()
                processed += 1
                import_results.append({
                    'row_number': index,
                    'username': user.username,
                    'status': 'success',
                    'errors': []
                })
            except Exception as e:
                import_results.append({
                    'row_number': index,
                    'username': username,
                    'status': 'error',
                    'errors': [str(e)]
                })
        else:
            errors = []
            for field, errs in form.errors.items():
                for err in errs:
                    errors.append(f"{field}: {err}")
            import_results.append({
                'row_number': index,
                'username': username,
                'status': 'error',
                'errors': errors
            })

    return render(request, 'auth/import_results.html', {
        'import_results': import_results,
        'processed_total': processed,
        'csv_total': total_rows,
    })




#  forget password and reset password views

@guest
def forget_password(request):
    """Handle forget password page and email validation"""
    form = ForgetPasswordForm()
    return render(request, 'auth/forget_password.html', {'form': form})


@require_POST
@guest
def validate_forget_password_email(request):
    """AJAX endpoint to validate email for password reset"""
    import json
    
    try:
        data = json.loads(request.body)
        email = data.get('email', '').strip()
        logger.info(f"Password reset requested for email: {email}")
        
        form = ForgetPasswordForm(data={'email': email})
        
        if form.is_valid():
            # Get the user
            user = User.objects.get(email=email)
            logger.info(f"User found: {user.username}")
            
            # Delete old tokens for this user
            PasswordResetToken.objects.filter(user=user, is_used=False).delete()
            
            reset_token = PasswordResetToken.objects.create(
                user=user,
                expires_at=timezone.now() + timedelta(minutes=5)
            )
            logger.info(f"Token created: {reset_token.token}")
            
            # Send email with reset link
            reset_link = request.build_absolute_uri(
                f'/auth/reset-password/{reset_token.token}/'
            )
            logger.info(f"Reset link: {reset_link}")
            
            subject = 'Password Reset Request'
            message = f'''
            Hello {user.first_name or user.username},

            You requested a password reset. Click the link below to reset your password:
            {reset_link}

            This link will expire in 5 minutes.

            If you did not request this, please ignore this email.

            Best regards,
            Auth Team
            '''
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                
                return JsonResponse({
                    'success': True,
                    'message': f'Password reset link sent to {email}. Check your inbox.',
                    'email': email
                })
            except Exception as e:
                reset_token.delete()
                return JsonResponse({
                    'success': False,
                    'message': 'Failed to send email. Please try again.'
                }, status=500)
        else:
            errors = form.errors.get('email', ['Invalid email'])
            return JsonResponse({
                'success': False,
                'message': errors[0] if errors else 'Invalid email address'
            }, status=400)
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid request data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)


@guest
def reset_password(request, token):
    """Handle password reset page"""
    logger.info(f"Reset password attempt with token: {token}")
    try:
        # First, check if token exists in database
        logger.info(f"Looking up token in database")
        try:
            reset_token = PasswordResetToken.objects.get(token=token)
            logger.info(f"Token found in database. Valid: {reset_token.is_valid()}")
        except PasswordResetToken.DoesNotExist:
            logger.warning(f"Token not found in database")
            return render(request, 'auth/reset_password_error.html', {
                'error_message': 'Invalid password reset link. Please request a new one.'
            })
        
        # Check if token is valid (not expired and not used)
        if not reset_token.is_valid():
            logger.warning(f"Token is not valid. Used: {reset_token.is_used}, Expired: {timezone.now() > reset_token.expires_at}")
            if reset_token.is_used:
                message = 'This password reset link has already been used.'
            else:
                message = 'This password reset link has expired. Please request a new one.'
            return render(request, 'auth/reset_password_error.html', {
                'error_message': message
            })
        
        # Get user from token
        user = reset_token.user
        logger.info(f"User verified: {user.username}")
        
        form = ResetPasswordForm()
        
        return render(request, 'auth/reset_password.html', {
            'form': form,
            'token': token,
            'email': user.email,
            'time_remaining': reset_token.get_time_remaining()
        })
    
    except Exception as e:
        logger.exception(f"Unexpected error in reset_password: {str(e)}")
        return render(request, 'auth/reset_password_error.html', {
            'error_message': f'An error occurred. Please request a new password reset link.'
        })


@require_POST
@guest
def validate_reset_password(request):
    """AJAX endpoint to validate password reset"""
    import json
    
    try:
        data = json.loads(request.body)
        token = data.get('token', '').strip()
        new_password = data.get('new_password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()
        
        logger.info(f"Password reset attempt with token: {token}")
        
        # Validate token exists in database
        try:
            reset_token = PasswordResetToken.objects.get(token=token)
            logger.info(f"Token found in database")
        except PasswordResetToken.DoesNotExist:
            logger.warning(f"Token not found in database")
            return JsonResponse({
                'success': False,
                'message': 'Invalid password reset link. Please request a new one.'
            }, status=400)
        
        # Check if token is valid (not expired and not used)
        if not reset_token.is_valid():
            logger.warning(f"Token is not valid")
            if reset_token.is_used:
                message = 'This password reset link has already been used.'
            else:
                message = 'Password reset link has expired. Please request a new one.'
            return JsonResponse({
                'success': False,
                'message': message
            }, status=400)
        
        # Validate passwords using form
        form = ResetPasswordForm(data={
            'new_password': new_password,
            'confirm_password': confirm_password
        })
        
        if form.is_valid():
            # Update user password
            user = reset_token.user
            user.set_password(new_password)
            user.save()
            
            # Mark token as used
            reset_token.is_used = True
            reset_token.save()
            
            # Send confirmation email
            subject = 'Password Reset Successful'
            message = f'''
            Hello {user.first_name or user.username},

            Your password has been successfully reset. You can now log in with your new password.

            If you did not reset your password, please contact support immediately.

            Best regards,
            Auth Team
            '''
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
            except:
                pass  # Email sending failed, but password was changed
            
            return JsonResponse({
                'success': True,
                'message': 'Password reset successfully! Redirecting to login...',
                'redirect': '/auth/login/'
            })
        else:
            errors = []
            for field, field_errors in form.errors.items():
                for error in field_errors:
                    errors.append(error)
            
            return JsonResponse({
                'success': False,
                'message': 'Password validation failed',
                'errors': errors
            }, status=400)
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid request data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)
