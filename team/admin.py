from django.contrib import admin
from .models import TeamMember

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'role', 'status', 'card_number', 'village', 'tehsil', 'mobile')
    list_filter = ('role', 'status', 'district')
    search_fields = ('full_name', 'mobile', 'card_number', 'village', 'tehsil')