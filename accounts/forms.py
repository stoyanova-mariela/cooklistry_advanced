from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from accounts.models import Profile


class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    email = forms.EmailField(
        required=True,
        label='Email address',
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email',
            }
        )
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Email already registered.')
        return email

    def save(self, commit=True):
        email = self.cleaned_data.get('email')
        user = super().save(commit=False)
        user.email = email

        if commit:
            user.save()
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your username',
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your password',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm your password',
        })


class ProfileEditForm(forms.ModelForm):
    username = forms.CharField(
        label='Username',
        disabled=True,
        required=False,
        help_text='Your username cannot be changed here.',
        widget=forms.TextInput(
            attrs={'class': 'form-control'}
        )
    )

    first_name = forms.CharField(
        max_length=150,
        required=False,
        label='First Name',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
        }),
    )

    last_name = forms.CharField(
        max_length=150,
        required=False,
        label='Last Name',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
        }),
    )

    class Meta:
        model = Profile
        fields = ['username', 'first_name', 'last_name', 'bio', 'profile_picture', 'favourite_cuisine']

        labels = {
            'bio': 'About Me',
            'profile_picture': 'Profile Picture',
            'favourite_cuisine': 'Favourite Cuisine',
        }
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Tell us something about yourself...',
                'rows': 4,
                'maxlength': 1000,
            }),
            'profile_picture': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
            'favourite_cuisine': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Italian, Bulgarian, Japanese',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial['username'] = self.instance.user.username
            self.initial['first_name'] = self.instance.user.first_name
            self.initial['last_name'] = self.instance.user.last_name

    def clean_profile_picture(self):
        picture = self.cleaned_data.get('profile_picture')
        uploaded_picture = self.files.get(self.add_prefix('profile_picture'))

        if uploaded_picture and uploaded_picture.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Profile picture must not exceed 5 MB.')

        return picture

    def clean_bio(self):
        bio = self.cleaned_data['bio'].strip()

        if len(bio) > 1000:
            raise forms.ValidationError('Bio must not exceed 1000 characters.')

        return bio

    def clean_favourite_cuisine(self):
        cuisine = self.cleaned_data['favourite_cuisine'].strip()

        if cuisine and len(cuisine) < 3:
            raise forms.ValidationError('Favourite cuisine must contain at least 3 characters.')

        return cuisine