from django.conf import settings
from django.db import models


class Task(models.Model):
    class Status(models.TextChoices):
        TODO = "todo", "未着手"
        DOING = "doing", "進行中"
        DONE = "done", "完了"

    title = models.CharField("タイトル", max_length=100)
    description = models.TextField("詳細", blank=True)
    status = models.CharField(
        "状態",
        max_length=10,
        choices=Status.choices,
        default=Status.TODO,
    )
    due_date = models.DateField("期限", null=True, blank=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )

    created_at = models.DateTimeField("作成日", auto_now_add=True)
    updated_at = models.DateTimeField("更新日", auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.owner})"
