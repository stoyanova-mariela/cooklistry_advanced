from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from recipes.models import Category, Recipe
from reviews.models import Review


class ReviewTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(
            username='reviewauthor',
            password='StrongPassword123!',
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            password='StrongPassword456!',
        )

        self.category = Category.objects.create(
            name='Desserts',
        )

        self.recipe = Recipe.objects.create(
            title='Chocolate Cake',
            instructions='Mix and bake.',
            preparation_time=45,
            servings=6,
            difficulty='easy',
            category=self.category,
            owner=self.other_user,
        )

        self.add_url = reverse(
            'reviews:review_add',
            kwargs={'recipe_pk': self.recipe.pk},
        )

        self.detail_url = reverse(
            'recipes:recipe_detail',
            kwargs={'pk': self.recipe.pk},
        )

        self.valid_data = {
            'rating': 5,
            'comment': 'A delicious recipe!',
        }

    def test_authenticated_user_can_create_review(self):
        self.client.force_login(self.author)

        response = self.client.post(
            self.add_url,
            {
                **self.valid_data,
                'author': self.other_user.pk,
            },
        )

        self.assertRedirects(response, self.detail_url)

        review = Review.objects.get(
            author=self.author,
            recipe=self.recipe,
        )

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, 'A delicious recipe!')
        self.assertEqual(review.author, self.author)
        self.assertEqual(review.recipe, self.recipe)

    def test_user_cannot_review_same_recipe_twice(self):
        Review.objects.create(
            author=self.author,
            recipe=self.recipe,
            rating=5,
            comment='My first review.',
        )

        self.client.force_login(self.author)

        response = self.client.post(
            self.add_url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 200)

        self.assertFormError(
            response.context['form'],
            None,
            'You have already reviewed this recipe.',
        )

        self.assertEqual(
            Review.objects.filter(
                author=self.author,
                recipe=self.recipe,
            ).count(),
            1,
        )

    def test_other_user_cannot_update_or_delete_review(self):
        review = Review.objects.create(
            author=self.author,
            recipe=self.recipe,
            rating=5,
            comment='My original review.',
        )

        edit_url = reverse(
            'reviews:review_edit',
            kwargs={'pk': review.pk},
        )

        delete_url = reverse(
            'reviews:review_delete',
            kwargs={'pk': review.pk},
        )

        self.client.force_login(self.other_user)

        for url in [edit_url, delete_url]:
            with self.subTest(url=url):
                self.assertEqual(
                    self.client.get(url).status_code,
                    403,
                )

                self.assertEqual(
                    self.client.post(url, {
                        'rating': 1,
                        'comment': 'Changed review.',
                    }).status_code,
                    403,
                )

        review.refresh_from_db()
        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, 'My original review.')
        self.assertEqual(review.author, self.author)
        self.assertTrue(Review.objects.filter(pk=review.pk).exists())

    def test_author_can_update_own_review(self):
        review = Review.objects.create(
            author=self.author,
            recipe=self.recipe,
            rating=5,
            comment='Original review.',
        )

        self.client.force_login(self.author)

        response = self.client.post(
            reverse(
                'reviews:review_edit',
                kwargs={'pk': review.pk},
            ),
            {
                'rating': 4,
                'comment': 'Updated review.',
            },
        )

        self.assertRedirects(response, self.detail_url)

        review.refresh_from_db()

        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, 'Updated review.')

    def test_author_can_delete_own_review(self):
        review = Review.objects.create(
            author=self.author,
            recipe=self.recipe,
            rating=5,
            comment='Original review.',
        )

        self.client.force_login(self.author)

        delete_url = reverse(
            'reviews:review_delete',
            kwargs={'pk': review.pk},
        )

        response = self.client.get(delete_url)
        self.assertTemplateUsed(response,'reviews/review_confirm_delete.html',)
        self.assertTrue(Review.objects.filter(pk=review.pk).exists())
        response = self.client.post(delete_url)
        self.assertRedirects(response, self.detail_url)
        self.assertFalse(Review.objects.filter(pk=review.pk).exists())

    def test_recipe_owner_cannot_access_review_form(self):
        self.client.force_login(self.other_user)
        response = self.client.get(self.add_url)
        self.assertEqual(response.status_code, 403)

    def test_recipe_owner_cannot_review_own_recipe(self):
        self.client.force_login(self.other_user)
        response = self.client.post(self.add_url, self.valid_data,)
        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            Review.objects.filter(
                author=self.other_user,
                recipe=self.recipe,
            ).exists()
        )
