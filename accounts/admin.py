from django.contrib import admin
from accounts.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'favourite_cuisine', 'created_at')
    search_fields = ('user__username', 'user__email', 'favourite_cuisine')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    list_filter = ('created_at',)
    list_per_page = 25
    list_select_related = ('user',)
    autocomplete_fields = ('user',)


admin.site.site_header = 'Cooklistry Administration'
admin.site.site_title = 'Cooklistry Admin'
admin.site.index_title = 'Cooklistry Management Dashboard'