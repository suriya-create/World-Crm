from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, BillingInformation, Order, Payment


class UserAdmin(BaseUserAdmin):
    ordering = ["email"]
    list_display = ["email", "full_name", "phone_number", "is_staff", "is_active", "date_joined"]
    search_fields = ["email", "full_name", "phone_number"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("full_name", "phone_number")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "phone_number", "password1", "password2"),
        }),
    )
    readonly_fields = ["date_joined"]


admin.site.register(User, UserAdmin)
admin.site.register(BillingInformation)
admin.site.register(Order)
admin.site.register(Payment)
