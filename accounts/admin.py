from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import MyUser

class MyuserAdmin(UserAdmin):
    list_display = ('empcode', 'name', 'email', 'dob', 'doj', 'is_active', 'is_staff')
    search_fields = ('empcode', 'name', 'email')
    ordering = ('empcode',)
    filter_horizontal = ()
    fieldsets = (
        (None, {'fields': ('empcode', 'password')}),
        ('Personal Info', {'fields': ('name', 'email', 'dob', 'doj')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_admin', 'is_superuser')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('empcode', 'name', 'email', 'dob', 'doj', 'password1', 'password2'),
        }),
    )

admin.site.register(MyUser, MyuserAdmin)

