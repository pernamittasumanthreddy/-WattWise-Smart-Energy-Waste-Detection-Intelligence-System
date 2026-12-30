from django.contrib import admin
from apps.accounts.models import LoginHistory, User

admin.site.register(User)
admin.site.register(LoginHistory)
