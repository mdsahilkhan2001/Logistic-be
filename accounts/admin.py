from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
	list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
	fieldsets = UserAdmin.fieldsets + (
		('Additional Info', {'fields': ('role', 'phone', 'company_name', 'timezone')}),
	)
	add_fieldsets = UserAdmin.add_fieldsets + (
		('Additional Info', {'fields': ('role', 'phone', 'company_name', 'timezone')}),
	)
