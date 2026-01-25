from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from auth_app.middlewares import auth
from .middlewares import auth, guest
from django.conf import settings
from .forms import CustomUserCreationForm
from django.contrib.auth import update_session_auth_hash
from .forms import UserUpdateForm, ProfileUpdateForm
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.core.mail import send_mail
from .models import Profile
from django.contrib.auth.models import User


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
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request,user)
            return redirect('dashboard')
    else:
        initial_data = {'username':'', 'password':''}
        form = AuthenticationForm(initial=initial_data)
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
    
    # City-wise count for bar chart
    city_data = Profile.objects.values('city').annotate(count=Count('city')).order_by('-count')
    city_labels = [item['city'] for item in city_data]
    city_counts = [item['count'] for item in city_data]
    
    # State-wise city count for line chart
    from .models import State
    state_data = State.objects.annotate(city_count=Count('profile__city', distinct=True))
    state_labels = [state.name for state in state_data]
    state_city_counts = [state.city_count for state in state_data]
    
    context = {
        'gender_labels': gender_labels,
        'gender_counts': gender_counts,
        'city_labels': city_labels,
        'city_counts': city_counts,
        'state_labels': state_labels,
        'state_city_counts': state_city_counts,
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


