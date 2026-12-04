from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.core.exceptions import ValidationError
from django.urls import reverse
from ingredients.models import Ingredient
from recipes.forms import CategoryForm, RecipeIngredientFormSet
from recipes.models import Category, Recipe, RecipeIngredient
from rest_framework.test import APITestCase


class RecipeModelTests(TestCase):
    def test_recipe_requires_positive_preparation_time(self):
        category = Category.objects.create(name='Desserts')

        recipe = Recipe(
            title='Chocolate Cake',
            instructions='Mix and bake.',
            preparation_time=0,
            servings=4,
            difficulty='easy',
            category=category,
        )

        with self.assertRaises(ValidationError) as error:
            recipe.full_clean()

        self.assertIn(
            'preparation_time',
            error.exception.message_dict,
        )


class CategoryFormTests(TestCase):
    def test_form_rejects_case_insensitive_duplicate_name(self):
        Category.objects.create(name='Desserts',)
        form = CategoryForm(data={
            'name': '  DESSERTS  ',
            'description': '',
        })

        self.assertFalse(form.is_valid())
        self.assertEqual(
            form.errors['name'],
            ['This category already exists.'],
        )


class RecipeFormTests(TestCase):
    def test_formset_requires_at_least_one_ingredient(self):
        formset = RecipeIngredientFormSet(data={
            'recipe_ingredients-TOTAL_FORMS': '0',
            'recipe_ingredients-INITIAL_FORMS': '0',
            'recipe_ingredients-MIN_NUM_FORMS': '0',
            'recipe_ingredients-MAX_NUM_FORMS': '1000',
        })

        self.assertFalse(formset.is_valid())
        self.assertIn(
            'Please add at least one ingredient to the recipe.',
            formset.non_form_errors(),
        )

    def test_formset_rejects_duplicate_ingredients(self):
        ingredient = Ingredient.objects.create(
            name='Sugar',
            default_unit='g',
        )

        formset = RecipeIngredientFormSet(data={
            'recipe_ingredients-TOTAL_FORMS': '2',
            'recipe_ingredients-INITIAL_FORMS': '0',
            'recipe_ingredients-MIN_NUM_FORMS': '0',
            'recipe_ingredients-MAX_NUM_FORMS': '1000',
            'recipe_ingredients-0-ingredient': ingredient.pk,
            'recipe_ingredients-0-quantity': '100',
            'recipe_ingredients-0-unit': 'g',
            'recipe_ingredients-1-ingredient': ingredient.pk,
            'recipe_ingredients-1-quantity': '200',
            'recipe_ingredients-1-unit': 'g',
        })
        self.assertFalse(formset.is_valid())
        self.assertTrue(formset.non_form_errors())


class RecipeViewTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='recipeowner',
            password='StrongPassword123!',
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            password='StrongPassword456!',
        )

        self.editor = User.objects.create_user(
            username='recipeeditor',
            password='StrongPassword789!',
        )

        self.editor.groups.add(
            Group.objects.get(name='Recipe Editors')
        )

        self.category = Category.objects.create(
            name='Desserts',
        )

        self.ingredient = Ingredient.objects.create(
            name='Sugar',
            default_unit='g',
        )

        self.recipe = Recipe.objects.create(
            title='Chocolate Cake',
            instructions='Mix and bake.',
            preparation_time=45,
            servings=6,
            difficulty='easy',
            category=self.category,
            owner=self.owner,
        )

        self.recipe_ingredient = RecipeIngredient.objects.create(
            recipe=self.recipe,
            ingredient=self.ingredient,
            quantity=200,
            unit='g',
        )

        self.list_url = reverse('recipes:recipe_list')
        self.add_url = reverse('recipes:recipe_add')

        self.detail_url = reverse(
            'recipes:recipe_detail',
            kwargs={'pk': self.recipe.pk},
        )

        self.edit_url = reverse(
            'recipes:recipe_edit',
            kwargs={'pk': self.recipe.pk},
        )

        self.delete_url = reverse(
            'recipes:recipe_delete',
            kwargs={'pk': self.recipe.pk},
        )

        self.valid_data = {
            'title': 'Vanilla Cake',
            'description': 'A homemade cake.',
            'instructions': 'Mix and bake.',
            'preparation_time': 40,
            'servings': 4,
            'difficulty': 'easy',
            'category': self.category.pk,

            'recipe_ingredients-TOTAL_FORMS': '1',
            'recipe_ingredients-INITIAL_FORMS': '0',
            'recipe_ingredients-MIN_NUM_FORMS': '0',
            'recipe_ingredients-MAX_NUM_FORMS': '1000',

            'recipe_ingredients-0-ingredient': self.ingredient.pk,
            'recipe_ingredients-0-quantity': '100',
            'recipe_ingredients-0-unit': 'g',
        }

    def test_authenticated_user_can_create_recipe(self):
        self.client.force_login(self.owner)

        data = {
            **self.valid_data,
            'owner': self.other_user.pk,
        }

        response = self.client.post(self.add_url, data)
        recipe = Recipe.objects.get(title='Vanilla Cake')
        self.assertRedirects(
            response,
            reverse(
                'recipes:recipe_detail',
                kwargs={'pk': recipe.pk},
            ),
        )

        self.assertEqual(recipe.owner, self.owner)
        self.assertIn(
            self.ingredient,
            recipe.ingredients.all(),
        )
        self.assertEqual(
            recipe.recipe_ingredients.get().quantity,
            100,
        )

    def test_owner_can_update_and_delete_recipe(self):
        self.client.force_login(self.owner)

        data = {
            **self.valid_data,
            'recipe_ingredients-INITIAL_FORMS': '1',
            'recipe_ingredients-0-id': self.recipe_ingredient.pk,
            'recipe_ingredients-0-recipe': self.recipe.pk,
        }

        response = self.client.post(self.edit_url, data)
        self.assertRedirects(response, self.detail_url)
        self.recipe.refresh_from_db()
        self.recipe_ingredient.refresh_from_db()
        self.assertEqual(self.recipe.title, 'Vanilla Cake')
        self.assertEqual(self.recipe.owner, self.owner)
        self.assertEqual(self.recipe_ingredient.quantity, 100)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'recipes/recipe_confirm_delete.html',
        )
        self.assertTrue(Recipe.objects.filter(pk=self.recipe.pk).exists())
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, self.list_url)
        self.assertFalse(Recipe.objects.filter(pk=self.recipe.pk).exists())
        self.assertFalse(
            RecipeIngredient.objects.filter(
                pk=self.recipe_ingredient.pk
            ).exists()
        )

    def test_other_user_cannot_update_or_delete_recipe(self):
        self.client.force_login(self.other_user)
        for url in [self.edit_url, self.delete_url]:
            with self.subTest(url=url):
                self.assertEqual(
                    self.client.get(url).status_code,
                    403,
                )
                self.assertEqual(
                    self.client.post(url, self.valid_data).status_code,
                    403,
                )
        self.recipe.refresh_from_db()
        self.assertEqual(self.recipe.title, 'Chocolate Cake')
        self.assertEqual(self.recipe.owner, self.owner)
        self.assertTrue(Recipe.objects.filter(pk=self.recipe.pk).exists())

    def test_recipe_editor_can_update_another_users_recipe(self):
        self.client.force_login(self.editor)
        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 200)

        data = {
            **self.valid_data,
            'recipe_ingredients-INITIAL_FORMS': '1',
            'recipe_ingredients-0-id': self.recipe_ingredient.pk,
            'recipe_ingredients-0-recipe': self.recipe.pk,
            'owner': self.editor.pk,
        }
        response = self.client.post(self.edit_url, data)

        self.assertRedirects(response, self.detail_url)
        self.recipe.refresh_from_db()
        self.recipe_ingredient.refresh_from_db()

        self.assertEqual(self.recipe.title, 'Vanilla Cake')
        self.assertEqual(self.recipe.owner, self.owner)
        self.assertEqual(self.recipe_ingredient.quantity, 100)

    def test_recipe_editor_can_delete_another_users_recipe(self):
        self.client.force_login(self.editor)
        response = self.client.get(self.delete_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipes/recipe_confirm_delete.html',)

        self.assertTrue(Recipe.objects.filter(pk=self.recipe.pk).exists())
        response = self.client.post(self.delete_url)

        self.assertRedirects(response, self.list_url)
        self.assertFalse(Recipe.objects.filter(pk=self.recipe.pk).exists())
        self.assertFalse(RecipeIngredient.objects.filter(pk=self.recipe_ingredient.pk).exists())

    def test_recipe_search_filter_and_sort(self):
        other_category = Category.objects.create(
            name='Breakfast',
        )

        other_recipe = Recipe.objects.create(
            title='Apple Pancakes',
            instructions='Mix and cook.',
            preparation_time=20,
            servings=2,
            difficulty='easy',
            category=other_category,
            owner=self.other_user,
        )

        response = self.client.get(
            self.list_url,
            {'search': 'chocolate'},
        )
        self.assertEqual(
            list(response.context['recipes']),
            [self.recipe],
        )
        response = self.client.get(
            self.list_url,
            {'category': other_category.pk},
        )
        self.assertEqual(
            list(response.context['recipes']),
            [other_recipe],
        )
        response = self.client.get(
            self.list_url,
            {'sort': 'az'},
        )
        self.assertEqual(
            list(response.context['recipes']),
            [other_recipe, self.recipe],
        )
        response = self.client.get(
            self.list_url,
            {'sort': 'za'},
        )
        self.assertEqual(
            list(response.context['recipes']),
            [self.recipe, other_recipe],
        )


class RecipeAPITests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='recipeowner',
            password='StrongPassword123!',
        )

        self.category = Category.objects.create(
            name='Desserts',
        )

        self.ingredient = Ingredient.objects.create(
            name='Sugar',
            default_unit='g',
        )

        self.recipe = Recipe.objects.create(
            title='Chocolate Cake',
            instructions='Mix and bake.',
            preparation_time=45,
            servings=6,
            difficulty='easy',
            category=self.category,
            owner=self.owner,
        )

        RecipeIngredient.objects.create(
            recipe=self.recipe,
            ingredient=self.ingredient,
            quantity=200,
            unit='g',
        )

    def test_recipe_list_api_is_public(self):
        response = self.client.get(reverse('recipes_api:recipe-list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['title'],
            'Chocolate Cake',
        )
        self.assertEqual(
            response.data[0]['owner'],
            self.owner.username,
        )

    def test_recipe_detail_api_returns_nested_data(self):
        response = self.client.get(
            reverse(
                'recipes_api:recipe-detail',
                kwargs={'pk': self.recipe.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['id'], self.recipe.pk)
        self.assertEqual(response.data['title'], 'Chocolate Cake')
        self.assertEqual(response.data['difficulty'], 'Easy')

        self.assertEqual(
            response.data['category']['name'],
            'Desserts',
        )

        ingredients = response.data['recipe_ingredients']

        self.assertEqual(len(ingredients), 1)
        self.assertEqual(ingredients[0]['ingredient'], 'Sugar')
        self.assertEqual(ingredients[0]['quantity'], 200)
        self.assertEqual(ingredients[0]['unit'], 'g')

