from django.test import TestCase
from django.contrib.auth.models import Group, User
from django.urls import reverse
from ingredients.forms import IngredientForm
from ingredients.models import Ingredient


class IngredientFormTests(TestCase):
    def test_form_rejects_case_insensitive_duplicate_name(self):
        Ingredient.objects.create(
            name='Milk',
            default_unit='ml',
            is_allergen=True,
        )

        form = IngredientForm(data={
            'name': '  MILK  ',
            'default_unit': 'ml',
            'is_allergen': True,
        })

        self.assertFalse(form.is_valid())
        self.assertEqual(
            form.errors['name'],
            ['An ingredient with this name already exists.'],
        )


class IngredientViewTests(TestCase):
    def setUp(self):
        self.regular_user = User.objects.create_user(
            username='regularuser',
            password='StrongPassword123!',
        )

        self.editor = User.objects.create_user(
            username='recipeeditor',
            password='StrongPassword123!',
        )

        self.editor.groups.add(
            Group.objects.get(name='Recipe Editors')
        )

        self.admin = User.objects.create_superuser(
            username='admin',
            password='StrongAdminPassword123!',
        )

        self.ingredient = Ingredient.objects.create(
            name='Milk',
            default_unit='ml',
            is_allergen=True,
        )

        self.list_url = reverse('ingredients:ingredient_list')
        self.add_url = reverse('ingredients:ingredient_add')

        self.edit_url = reverse(
            'ingredients:ingredient_edit',
            kwargs={'pk': self.ingredient.pk},
        )

        self.delete_url = reverse(
            'ingredients:ingredient_delete',
            kwargs={'pk': self.ingredient.pk},
        )

        self.valid_data = {
            'name': 'Sugar',
            'default_unit': 'g',
            'is_allergen': False,
        }

    def test_regular_user_cannot_manage_ingredients(self):
        self.client.force_login(self.regular_user)
        for url in [
            self.add_url,
            self.edit_url,
            self.delete_url,
        ]:
            with self.subTest(url=url):
                self.assertEqual(
                    self.client.get(url).status_code,
                    403,
                )

                self.assertEqual(
                    self.client.post(url, self.valid_data).status_code,
                    403,
                )

        self.assertEqual(Ingredient.objects.count(), 1)
        self.ingredient.refresh_from_db()
        self.assertEqual(self.ingredient.name, 'Milk')

    def test_superuser_can_manage_ingredients(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            self.add_url,
            self.valid_data,
        )

        self.assertRedirects(response, self.list_url)
        self.assertTrue(Ingredient.objects.filter(name='Sugar').exists())

        response = self.client.post(
            self.edit_url,
            {
                'name': 'Almond Milk',
                'default_unit': 'ml',
                'is_allergen': True,
            },
        )

        self.assertRedirects(response, self.list_url)
        self.ingredient.refresh_from_db()
        self.assertEqual(self.ingredient.name, 'Almond Milk')
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'ingredients/ingredient_confirm_delete.html',)
        self.assertTrue(Ingredient.objects.filter(pk=self.ingredient.pk).exists())
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, self.list_url)
        self.assertFalse(Ingredient.objects.filter(pk=self.ingredient.pk).exists())

    def test_recipe_editor_cannot_manage_ingredients(self):
        self.client.force_login(self.editor)

        for url in [
            self.add_url,
            self.edit_url,
            self.delete_url,
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, self.valid_data).status_code, 403)

        self.assertEqual(Ingredient.objects.count(), 1)
        self.ingredient.refresh_from_db()
        self.assertEqual(self.ingredient.name, 'Milk')
