from django.contrib import admin
from meal_plans.models import MealPlan


@admin.register(MealPlan)
class MealPlanAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'owner',
        'week_start',
        'created_at',
    )

    search_fields = (
        'title',
        'owner__username',
        'notes',
    )

    list_filter = (
        'week_start',
        'created_at',
    )

    ordering = ('-week_start',)
    list_per_page = 25
    list_select_related = ('owner',)
    autocomplete_fields = ('owner',)
    filter_horizontal = ('recipes',)
    readonly_fields = ('created_at',)