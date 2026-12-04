from django.contrib import admin
from ingredients.models import Ingredient


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'default_unit', 'is_allergen')
    search_fields = ('name',)
    list_filter = ('default_unit', 'is_allergen')
    ordering = ('name',)
    list_per_page = 25
