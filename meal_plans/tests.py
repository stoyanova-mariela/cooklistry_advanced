from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date
from meal_plans.forms import MealPlanForm
from meal_plans.models import MealPlan
from recipes.models import Category, Recipe


class MealPlanTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='planowner',
            password='StrongPassword123!',
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            password='StrongPassword456!',
        )
        self.category = Category.objects.create(
            name='Main Dishes',
        )
        self.recipe = Recipe.objects.create(
            title='Homemade Pasta',
            instructions='Cook the pasta.',
            preparation_time=30,
            servings=4,
            difficulty='easy',
            category=self.category,
            owner=self.owner,
        )
        self.meal_plan = MealPlan.objects.create(
            owner=self.owner,
            title='Weekly Meal Plan',
            week_start=date(2026, 11, 30),
        )
        self.meal_plan.recipes.add(self.recipe)
        self.list_url = reverse('meal_plans:meal_plan_list')
        self.create_url = reverse('meal_plans:meal_plan_create')
        self.detail_url = reverse(
            'meal_plans:meal_plan_detail',
            kwargs={'pk': self.meal_plan.pk},
        )
        self.edit_url = reverse(
            'meal_plans:meal_plan_edit',
            kwargs={'pk': self.meal_plan.pk},
        )
        self.delete_url = reverse(
            'meal_plans:meal_plan_delete',
            kwargs={'pk': self.meal_plan.pk},
        )
        self.valid_data = {
            'title': 'Healthy Weekly Plan',
            'week_start': '2026-11-30',
            'notes': 'Healthy meals for the week.',
            'recipes': [self.recipe.pk],
        }

    def test_meal_plan_must_start_on_monday(self):
        data = {
            **self.valid_data,
            'week_start': '2026-12-01',
        }

        form = MealPlanForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertEqual(
            form.errors['week_start'],
            ['Meal plan must start on a Monday.'],
        )

    def test_owner_can_manage_meal_plan(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            self.create_url,
            {
                **self.valid_data,
                'owner': self.other_user.pk,
            },
        )

        self.assertRedirects(response, self.list_url)
        new_plan = MealPlan.objects.get(
            title='Healthy Weekly Plan'
        )

        self.assertEqual(new_plan.owner, self.owner)
        self.assertIn(self.recipe, new_plan.recipes.all())

        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['meal_plan'],
            self.meal_plan,
        )

        form = MealPlanForm(instance=self.meal_plan)
        self.assertTrue(
            form.fields['created_at_display'].disabled
        )

        original_created_at = self.meal_plan.created_at
        response = self.client.post(
            self.edit_url,
            {
                **self.valid_data,
                'title': 'Updated Weekly Plan',
                'created_at_display': '01/01/2000 00:00',
            },
        )

        self.assertRedirects(response, self.list_url)
        self.meal_plan.refresh_from_db()
        self.assertEqual(
            self.meal_plan.title,
            'Updated Weekly Plan',
        )
        self.assertEqual(
            self.meal_plan.created_at,
            original_created_at,
        )

        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'meal_plans/meal_plan_confirm_delete.html',
        )
        self.assertTrue(
            MealPlan.objects.filter(pk=self.meal_plan.pk).exists()
        )

        response = self.client.post(self.delete_url)
        self.assertRedirects(response, self.list_url)
        self.assertFalse(
            MealPlan.objects.filter(pk=self.meal_plan.pk).exists()
        )
        self.assertTrue(
            Recipe.objects.filter(pk=self.recipe.pk).exists()
        )

    def test_other_user_cannot_access_or_manage_meal_plan(self):
        self.client.force_login(self.other_user)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            self.meal_plan,
            response.context['meal_plans'],
        )

        for url in [
            self.detail_url,
            self.edit_url,
            self.delete_url,
        ]:
            with self.subTest(url=url):
                self.assertEqual(
                    self.client.get(url).status_code,
                    404,
                )

        for url in [self.edit_url, self.delete_url]:
            with self.subTest(url=url):
                self.assertEqual(
                    self.client.post(url, self.valid_data).status_code,
                    404,
                )

        self.meal_plan.refresh_from_db()
        self.assertEqual(
            self.meal_plan.title,
            'Weekly Meal Plan',
        )
        self.assertEqual(self.meal_plan.owner, self.owner)
        self.assertTrue(
            MealPlan.objects.filter(pk=self.meal_plan.pk).exists()
        )
