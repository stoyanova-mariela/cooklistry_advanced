from django.contrib import admin
from recipes.models import Category, Recipe, RecipeIngredient
from recipes.forms import RecipeIngredientFormSet, RecipeAdminForm


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)
    ordering = ('name',)
    list_per_page = 25


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    formset = RecipeIngredientFormSet
    extra = 1
    autocomplete_fields = ('ingredient',)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    form = RecipeAdminForm

    list_display = (
        'title',
        'category',
        'owner',
        'difficulty',
        'preparation_time',
        'servings',
    )

    search_fields = (
        'title',
        'description',
        'owner__username',
        'category__name',
    )

    list_filter = (
        'category',
        'difficulty',
    )

    ordering = ('title',)
    list_per_page = 25
    list_select_related = ('category', 'owner')
    autocomplete_fields = ('category', 'owner')

    inlines = [RecipeIngredientInline]