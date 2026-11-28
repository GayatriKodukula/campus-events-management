from django import forms
from django.conf import settings
from django.contrib.auth import authenticate
from .models import User, Event, EventRegistration


def is_authorized_email(email):
    if not email or '@' not in email:
        return False
    domain = email.split('@')[-1].strip().lower()
    return domain in [d.lower() for d in settings.AUTHORIZED_EMAIL_DOMAINS]


class StudentSignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Choose a secure password', 'class': 'form-input'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Re-enter your password', 'class': 'form-input'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'roll_no', 'branch', 'year', 'college']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'e.g. 23e51a6622', 'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'placeholder': 'e.g. 23e51a6622@hitam.org', 'class': 'form-input'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First Name', 'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last Name', 'class': 'form-input'}),
            'roll_no': forms.TextInput(attrs={'placeholder': 'e.g. 23E51A6622', 'class': 'form-input'}),
            'branch': forms.TextInput(attrs={'placeholder': 'e.g. CSM, CSE, ECE', 'class': 'form-input'}),
            'year': forms.TextInput(attrs={'placeholder': 'e.g. 3rd Year', 'class': 'form-input'}),
            'college': forms.TextInput(attrs={'placeholder': 'e.g. HITAM', 'class': 'form-input'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not is_authorized_email(email):
            allowed = ", ".join([f"@{d}" for d in settings.AUTHORIZED_EMAIL_DOMAINS])
            raise forms.ValidationError(f"Only authorized college email addresses ({allowed}) are permitted to create an account.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.role = 'student'
        # Default interest categories
        user.interests = ['AI_ML', 'TECH_FEST', 'HACKATHON']
        if commit:
            user.save()
        return user


class AdminSignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-input'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password', 'class': 'form-input'}))
    admin_secret = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter Admin Authorization Code (ADMIN2025)', 'class': 'form-input'}),
        help_text="Requires official authorization code to create admin accounts."
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Admin Username', 'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'placeholder': 'e.g. admin@hitam.org', 'class': 'form-input'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First Name', 'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last Name', 'class': 'form-input'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not is_authorized_email(email):
            allowed = ", ".join([f"@{d}" for d in settings.AUTHORIZED_EMAIL_DOMAINS])
            raise forms.ValidationError(f"Authorized institution email ({allowed}) required.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Account with this email already exists.")
        return email

    def clean_admin_secret(self):
        secret = self.cleaned_data.get('admin_secret', '').strip()
        if secret != settings.ADMIN_SIGNUP_SECRET:
            raise forms.ValidationError("Invalid Admin Authorization Code.")
        return secret

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.role = 'admin'
        user.is_staff = True
        if commit:
            user.save()
        return user


class EventForm(forms.ModelForm):
    date = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local', 'class': 'form-input'},
            format='%Y-%m-%dT%H:%M'
        )
    )

    class Meta:
        model = Event
        fields = [
            'title', 'description', 'category', 'date', 'venue', 'image',
            'seats_available', 'tags', 'stay_required', 'stay_duration', 'pros', 'cons'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Enter event title', 'class': 'form-input'}),
            'description': forms.Textarea(attrs={'placeholder': 'Write a short description about the event', 'rows': 4, 'class': 'form-input'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'venue': forms.TextInput(attrs={'placeholder': 'Enter event venue', 'class': 'form-input'}),
            'image': forms.FileInput(attrs={'class': 'form-file-input'}),
            'seats_available': forms.NumberInput(attrs={'value': 100, 'min': 1, 'class': 'form-input'}),
            'tags': forms.TextInput(attrs={'placeholder': 'e.g. #Free Entry, #Limited Seats', 'class': 'form-input'}),
            'stay_required': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'stay_duration': forms.TextInput(attrs={'placeholder': 'e.g., 2 days, overnight', 'class': 'form-input'}),
            'pros': forms.Textarea(attrs={'placeholder': 'List benefits or highlights...', 'rows': 3, 'class': 'form-input'}),
            'cons': forms.Textarea(attrs={'placeholder': 'List conditions or drawbacks...', 'rows': 3, 'class': 'form-input'}),
        }


class EventRegistrationForm(forms.Form):
    agree_conditions = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        error_messages={'required': 'You must agree to the conditions to register.'}
    )
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your full name', 'class': 'form-input'})
    )
    roll_no = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your roll number', 'class': 'form-input'})
    )
    branch = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your branch (e.g., CSE)', 'class': 'form-input'})
    )
    year = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your year (e.g., 3rd Year)', 'class': 'form-input'})
    )
    college = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your college name', 'class': 'form-input'})
    )


class SettingsForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Full Name', 'class': 'form-input'})
    )

    class Meta:
        model = User
        fields = ['email', 'avatar']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-input', 'readonly': 'readonly'}),
            'avatar': forms.FileInput(attrs={'class': 'form-file-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields['full_name'].initial = self.instance.display_name

    def save(self, commit=True):
        user = super().save(commit=False)
        full_name = self.cleaned_data.get('full_name', '').strip()
        if ' ' in full_name:
            parts = full_name.split(' ', 1)
            user.first_name = parts[0]
            user.last_name = parts[1]
        else:
            user.first_name = full_name
            user.last_name = ''
        if commit:
            user.save()
        return user
