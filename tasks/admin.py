from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "due_date", "owner", "updated_at")
    list_filter = ("status", "due_date")
    search_fields = ("title", "description")
    ordering = ("-updated_at",)
