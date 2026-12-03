from django.test import TestCase
from unittest.mock import patch
from django.contrib.auth.models import User
from django.urls import reverse
from accounts.forms import ProfileEditForm
from accounts.models import Profile
from django.core import mail
from django.test import override_settings
from accounts.tasks import send_welcome_email


class RegistrationTests(TestCase):
    def setUp(self):
        self.register_url = reverse('accounts:register')
        self.valid_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'StrongPassword123!',
            'password2': 'StrongPassword123!',
        }

    @patch('accounts.views.send_welcome_email.delay_on_commit')
    def test_successful_registration(self, mock_task):
        response = self.client.post(
            self.register_url,
            self.valid_data,
        )

        self.assertRedirects(response, '/')
        user = User.objects.get(username='newuser')
        self.assertEqual(user.email, 'newuser@example.com')
        self.assertTrue(user.check_password('StrongPassword123!'))

        mock_task.assert_called_once_with(
            'newuser@example.com',
            'newuser',
        )

    def test_registration_with_duplicate_email(self):
        User.objects.create_user(
            username='existinguser',
            email='newuser@example.com',
            password='StrongPassword123!',
        )

        data = {
            **self.valid_data,
            'email': 'NEWUSER@example.com',
        }

        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'],
            'email',
            'Email already registered.',
        )
        self.assertFalse(
            User.objects.filter(username='newuser').exists()
        )


class UserSignalsTests(TestCase):
    def test_profile_and_group_are_assigned_automatically(self):
        user = User.objects.create_user(
            username='testuser',
            password='StrongPassword123!',
        )
        self.assertTrue(
            Profile.objects.filter(user=user).exists()
        )
        self.assertTrue(
            user.groups.filter(name='Regular Users').exists()
        )


class AuthenticationTests(TestCase):
    def test_successful_login_and_logout(self):
        user = User.objects.create_user(
            username='testuser',
            password='StrongPassword123!',
        )

        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': user.username,
                'password': 'StrongPassword123!',
            },
        )

        self.assertRedirects(response, reverse('recipes:home'))
        self.assertIn('_auth_user_id', self.client.session)

        response = self.client.post(reverse('accounts:logout'))

        self.assertRedirects(response, reverse('accounts:login'))
        self.assertNotIn('_auth_user_id', self.client.session)


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='StrongPassword123!',
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            password='StrongPassword456!',
        )

        self.profile_url = reverse('accounts:profile_detail')
        self.edit_url = reverse('accounts:profile_edit')
        self.delete_url = reverse('accounts:profile_delete')

    def test_anonymous_user_cannot_access_profile_pages(self):
        for url in [
            self.profile_url,
            self.edit_url,
            self.delete_url,
        ]:
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertRedirects(
                    response,
                    f"{reverse('accounts:login')}?next={url}",
                )

    def test_user_can_update_only_own_profile(self):
        self.client.force_login(self.user)
        form = ProfileEditForm(instance=self.user.profile)
        self.assertTrue(form.fields['username'].disabled)

        response = self.client.post(
            self.edit_url,
            {
                'username': 'changedusername',
                'user': self.other_user.pk,
                'id': self.other_user.profile.pk,
                'bio': 'I love cooking.',
                'favourite_cuisine': 'Italian',
            },
        )

        self.assertRedirects(response, self.profile_url)
        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        self.other_user.profile.refresh_from_db()
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.profile.bio, 'I love cooking.')
        self.assertEqual(self.user.profile.favourite_cuisine, 'Italian')
        self.assertEqual(self.other_user.profile.bio, '')
        self.assertEqual(self.other_user.profile.favourite_cuisine, '')


class CeleryTaskTests(TestCase):
    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'
    )
    def test_send_welcome_email_task(self):
        result = send_welcome_email.apply(
            args=('test@example.com', 'testuser'),
            throw=True,
        )

        self.assertTrue(result.successful())
        self.assertEqual(len(mail.outbox), 1)

        email = mail.outbox[0]

        self.assertEqual(email.subject, 'Welcome to Cooklistry!')
        self.assertEqual(email.to, ['test@example.com'])
        self.assertIn('testuser', email.body)

