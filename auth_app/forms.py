from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Profile, State
import re
from .validators import validate_name
from .validators import (
    validate_phone, validate_city,
    validate_address, validate_pin_code
)

HOBBY_CHOICES = [
    ('Reading', 'Reading'), 
    ('Traveling', 'Traveling'),
    ('Sports', 'Sports'),
    ('Music', 'Music'),
    ('Gaming', 'Gaming'),
]


class CustomAuthenticationForm(AuthenticationForm):
    """Custom authentication form with specific error messages for username and password"""
    
    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            # Check if username exists
            if not User.objects.filter(username=username).exists():
                self.add_error('username', 'Username does not exist. Please check and try again.')
                return self.cleaned_data
            
            # If username exists, validate password using Django's authenticate
            from django.contrib.auth import authenticate
            self.user_cache = authenticate(
                self.request, username=username, password=password
            )
            
            if self.user_cache is None:
                # Username exists but password is wrong
                self.add_error('password', 'Incorrect password. Please try again.')
                return self.cleaned_data
            
            # Check if user is active
            elif not self.user_cache.is_active:
                self.add_error(None, 'This account is disabled.')
        
        return self.cleaned_data



class CustomUserCreationForm(UserCreationForm):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    Hobbies_CHOICES = HOBBY_CHOICES

    first_name = forms.CharField(
        max_length=30,
        required=True,
        strip=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'})
    )

    last_name = forms.CharField(
        max_length=30,
        required=True,
        strip=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'})
    )

    gender = forms.ChoiceField(
        choices=GENDER_CHOICES,
    widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
    required=True
)    
    hobbies = forms.MultipleChoiceField(
        choices=HOBBY_CHOICES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=True
    )
    address = forms.CharField(
        max_length=255,
        required=True, 
        widget=forms.Textarea(attrs={'class': 'form-control','rows':3, 'placeholder': ' Enter your Address'})
    )
    city = forms.CharField(
        max_length=30,
        required=True, 
        strip=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    state = forms.ModelChoiceField(
        queryset=State.objects.all(),
        empty_label="Select State",
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email'
        })
    )

    phone = forms.CharField(
        required=True,
        max_length=10,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'})
    )
    pin_code = forms.CharField(
        required=True, 
        max_length=6,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pin Code'})
    )
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/jpeg,image/png,image/jpg'})
    )
    class Meta:
        model = User
        fields = (
            'username', 'first_name', 'last_name',
            'email', 'phone', 'password1', 'password2'
        )
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['state'].queryset = State.objects.all()

        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })

        self.fields['password1'].help_text = '''
        <small class="form-text text-muted">
            <strong>Password Requirements:</strong><br>
            • Minimum 8 characters<br>
            • At least 1 uppercase letter<br>
            • At least 1 lowercase letter<br>
            • At least 1 number<br>
            • At least 1 special character (@)<br>
            <em>Example: Password@123</em>
        </small>
        '''

    # ---------- VALIDATIONS ----------

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.fullmatch(r'[6-9]\d{9}', phone):
            raise forms.ValidationError('Enter a valid 10-digit phone number starting with 6, 7,8 or 9.')
        return phone
    def clean_city(self):
        city = self.cleaned_data.get('city')
        if city != city.strip():
            raise forms.ValidationError("City should not contain leading or trailing spaces.")

        
        if not re.fullmatch(r'[A-Za-z]+( [A-Za-z]+)*', city):
            raise forms.ValidationError(
                "City should contain only alphabetical characters."
            )

        return city
    
    def clean_state(self):
        state = self.cleaned_data.get('state')

        if state is None:
            raise forms.ValidationError("Please select a state")

        return state
  

    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')

    
        if first_name != first_name.strip():
            raise forms.ValidationError(
                "First name  should not contain leading or trailing spaces."
            )

        
        if re.search(r'\s{2,}', first_name):
            raise forms.ValidationError(
                "First name should not contain more than one space between words."
            )

        
        if not re.fullmatch(r'[A-Za-z]+( [A-Za-z]+)*', first_name):
            raise forms.ValidationError(
                "First name should contain only alphabetical characters."
            )

        return first_name
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')

        
        if last_name != last_name.strip():
            raise forms.ValidationError(
                "Last name should not contain leading or trailing spaces."
            )

        
        if re.search(r'\s{2,}', last_name):
            raise forms.ValidationError(
                "Last name should not contain more than one space between words."
            )

        
        if not re.fullmatch(r'[A-Za-z]+( [A-Za-z]+)*', last_name):
            raise forms.ValidationError(
                "Last name should contain only alphabetical characters."
            )

        return last_name
    def clean_address(self):
        address = self.cleaned_data.get('address')
        
        if re.search(r'\s{2,}', address):
            raise forms.ValidationError(
                "Address should not contain more than one space between words."
            )
        
        return address
    def clean_pin_code(self):
        pin_code = self.cleaned_data.get('pin_code')

        regex = r'^[1-9][0-9]{2}\s?[0-9]{3}$'

        if not re.match(regex, pin_code):
            raise forms.ValidationError(
                "Enter a valid Indian  Pin Code (e.g. 302001 )"
            )
        return pin_code
    
    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image:
            # Check file extension
            valid_extensions = ['.jpg', '.jpeg', '.png']
            ext = image.name.lower().split('.')[-1]
            if f'.{ext}' not in valid_extensions:
                raise forms.ValidationError(
                    "Only JPG, JPEG, and PNG files are allowed."
                )
            # Check file size (max 2MB)
            if image.size > 2 * 1024 * 1024:
                raise forms.ValidationError(
                    "Image file size should not exceed 2MB."
                )
        return image


    

    def save(self, commit=True):
        user = super().save(commit=True)
        
        defaults = {
            'gender': self.cleaned_data.get('gender'),
            'hobbies': ", ".join(self.cleaned_data.get('hobbies', [])),
            'phone': self.cleaned_data.get('phone'),
            'address': self.cleaned_data.get('address'),
            'city': self.cleaned_data.get('city'),
            'state': self.cleaned_data.get('state'),
            'pin_code': self.cleaned_data.get('pin_code'),
        }
        
        if self.cleaned_data.get('profile_image'):
            defaults['profile_image'] = self.cleaned_data.get('profile_image')
        
        Profile.objects.update_or_create(
            user=user,
            defaults=defaults
        )
        return user

class UserUpdateForm(forms.ModelForm):
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        validate_name(first_name, "First name")
        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        validate_name(last_name, "Last name")
        return last_name
    def clean_email(self):
        email = self.cleaned_data.get('email')

        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is already registered.")

        return email

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
class ProfileUpdateForm(forms.ModelForm):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    gender = forms.ChoiceField(
        choices=GENDER_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True
    )
    hobbies = forms.MultipleChoiceField(
        choices=HOBBY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/jpeg,image/png,image/jpg'})
    )

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        validate_phone(phone)
        return phone

    def clean_city(self):
        city = self.cleaned_data.get('city')
        validate_city(city)
        return city

    def clean_address(self):
        address = self.cleaned_data.get('address')
        validate_address(address)
        return address

    def clean_pin_code(self):
        pin_code = self.cleaned_data.get('pin_code')
        validate_pin_code(pin_code)
        return pin_code

    def clean_state(self):
        state = self.cleaned_data.get('state')
        if state is None:
            raise forms.ValidationError("Please select a state")
        return state
    
    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image:
            # Check file extension
            valid_extensions = ['.jpg', '.jpeg', '.png']
            ext = image.name.lower().split('.')[-1]
            if f'.{ext}' not in valid_extensions:
                raise forms.ValidationError(
                    "Only JPG, JPEG, and PNG files are allowed."
                )
            # Check file size (max 2MB)
            if image.size > 2 * 1024 * 1024:
                raise forms.ValidationError(
                    "Image file size should not exceed 2MB."
                )
        return image

    class Meta:
        model = Profile
        fields = [
            'phone', 'address', 'state',
            'city', 'pin_code', 'gender', 'profile_image'
        ]

        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.Select(attrs={'class': 'form-control'}),
            'pin_code': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['state'].queryset = State.objects.all()


class ForgetPasswordForm(forms.Form):
    """Form for requesting password reset via email"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your registered email',
            'id': 'forgetPasswordEmail'
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError('No account found with this email address.')
        return email


class ResetPasswordForm(forms.Form):
    """Form for resetting password with new password"""
    new_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new password',
            'id': 'newPassword'
        })
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm new password',
            'id': 'confirmPassword'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')

        if new_password and confirm_password:
            if new_password != confirm_password:
                self.add_error('confirm_password', 'Passwords do not match.')

            # Check password requirements
            if len(new_password) < 8:
                self.add_error('new_password', 'Password must be at least 8 characters long.')
            elif not any(c.isupper() for c in new_password):
                self.add_error('new_password', 'Password must contain at least one uppercase letter.')
            elif not any(c.islower() for c in new_password):
                self.add_error('new_password', 'Password must contain at least one lowercase letter.')
            elif not any(c.isdigit() for c in new_password):
                self.add_error('new_password', 'Password must contain at least one number.')
            elif '@' not in new_password:
                self.add_error('new_password', 'Password must contain at least one special character (@).')

        return cleaned_data
