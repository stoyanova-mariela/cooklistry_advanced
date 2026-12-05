from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image
from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from ingredients.models import Ingredient
from recipes.forms import RecipeForm
from recipes.models import Category, Recipe


class RecipeImageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            username='imageowner',
            password='StrongPassword123!',
        )

        cls.category = Category.objects.create(
            name='Desserts',
        )

        cls.ingredient = Ingredient.objects.create(
            name='Sugar',
            default_unit='g',
        )

        cls.recipe = Recipe.objects.create(
            title='Chocolate Cake',
            instructions='Mix and bake.',
            preparation_time=45,
            servings=4,
            difficulty='easy',
            category=cls.category,
            owner=cls.owner,
        )

    def setUp(self):
        self.valid_data = {
            'title': 'Vanilla Cake',
            'description': 'A homemade cake.',
            'instructions': 'Mix and bake.',
            'preparation_time': 40,
            'servings': 4,
            'difficulty': 'easy',
            'category': self.category.pk,
        }

    @staticmethod
    def create_image(size=(100, 100), image_format='PNG',):
        buffer = BytesIO()
        Image.new('RGB', size, 'green').save(buffer, format=image_format,)

        return SimpleUploadedFile(
            name=f'recipe.{image_format.lower()}',
            content=buffer.getvalue(),
            content_type=f'image/{image_format.lower()}',
        )

    def test_recipe_image_is_optional(self):
        form = RecipeForm(data=self.valid_data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertFalse(form.save(commit=False).image)

    def test_valid_recipe_image_is_accepted(self):
        self.client.force_login(self.owner)

        data = {
            **self.valid_data,
            'image': self.create_image(),
            'recipe_ingredients-TOTAL_FORMS': '1',
            'recipe_ingredients-INITIAL_FORMS': '0',
            'recipe_ingredients-MIN_NUM_FORMS': '0',
            'recipe_ingredients-MAX_NUM_FORMS': '1000',
            'recipe_ingredients-0-ingredient': self.ingredient.pk,
            'recipe_ingredients-0-quantity': '100',
            'recipe_ingredients-0-unit': 'g',
        }

        with TemporaryDirectory() as media_root:
            with self.settings(
                MEDIA_ROOT=media_root,
                MEDIA_URL='/media/',
                STORAGES={
                    **settings.STORAGES,
                    'default': {
                        'BACKEND': (
                            'django.core.files.storage.FileSystemStorage'
                        ),
                    },
                },
            ):
                response = self.client.post(reverse('recipes:recipe_add'), data,)

                self.assertEqual(response.status_code, 302)
                recipe = Recipe.objects.get(title='Vanilla Cake',)
                self.assertTrue(recipe.image)
                self.assertTrue(recipe.image.storage.exists(recipe.image.name))

                api_response = self.client.get(
                    reverse(
                        'recipes_api:recipe-detail',
                        kwargs={'pk': recipe.pk},
                    )
                )

                self.assertEqual(api_response.status_code, 200)
                self.assertEqual(
                    api_response.json()['image'],
                    api_response.wsgi_request.build_absolute_uri(recipe.image.url),
                )

    def test_oversized_recipe_image_is_rejected(self):
        image = self.create_image(
            size=(1400, 1400),
            image_format='BMP',
        )

        self.assertGreater(
            image.size,
            5 * 1024 * 1024,
        )

        form = RecipeForm(
            data=self.valid_data,
            files={'image': image},
        )

        self.assertFalse(form.is_valid())
        self.assertIn(
            'Recipe image must not exceed 5 MB.',
            form.errors['image'],
        )

    def test_invalid_image_is_rejected(self):
        image = SimpleUploadedFile(
            'invalid.png',
            b'This is not a valid image.',
            content_type='image/png',
        )

        form = RecipeForm(
            data=self.valid_data,
            files={'image': image},
        )

        self.assertFalse(form.is_valid())
        self.assertIn('image', form.errors)

    def test_recipe_api_returns_null_without_image(self):
        response = self.client.get(
            reverse(
                'recipes_api:recipe-detail',
                kwargs={'pk': self.recipe.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()['image'])
