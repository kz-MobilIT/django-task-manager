from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import Task
from .forms import TaskForm
from django.db.models import Q
from datetime import timedelta
from django.utils import timezone
from django.db.models import Count
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST

@login_required
def dashboard(request):
    qs = Task.objects.filter(owner=request.user)
    recent_tasks = (
        qs.exclude(status=Task.Status.DONE)
          .order_by("-updated_at")[:10]
    )

    # 状態ごとの件数
    status_counts = (
        qs.values("status")
        .annotate(count=Count("id"))
    )
    counts_map = {row["status"]: row["count"] for row in status_counts}

    todo_count = counts_map.get(Task.Status.TODO, 0)
    doing_count = counts_map.get(Task.Status.DOING, 0)
    done_count = counts_map.get(Task.Status.DONE, 0)
    total_count = todo_count + doing_count + done_count

    # 割合 (%)
    if total_count > 0:
        todo_pct = round(todo_count * 100 / total_count)
        doing_pct = round(doing_count * 100 / total_count)
        done_pct = round(done_count * 100 / total_count)
    else:
        todo_pct = doing_pct = done_pct = 0

    # 期限系
    today = timezone.localdate()
    soon = today + timedelta(days=7)
    due_soon_tasks = (
        qs.filter(due_date__isnull=False, due_date__range=(today, soon))
        .exclude(status=Task.Status.DONE)
        .order_by("due_date", "-updated_at")[:10]
    )
        # 期限切れタスク（今日より前）※未完了だけ
    overdue_tasks = (
        qs.filter(due_date__isnull=False, due_date__lt=today)
          .exclude(status=Task.Status.DONE)
          .order_by("due_date", "-updated_at")[:10]
    )

    overdue_count = (
        qs.filter(due_date__isnull=False, due_date__lt=today)
        .exclude(status=Task.Status.DONE)
        .count()
    )

    due_soon_count = (
        qs.filter(due_date__isnull=False, due_date__range=(today, soon))
        .exclude(status=Task.Status.DONE)
        .count()
    )
    
    context = {
        "total_count": total_count,
        "todo_count": todo_count,
        "doing_count": doing_count,
        "done_count": done_count,
        "today": today,
        "soon": soon,
        "due_soon_tasks": due_soon_tasks,
        "overdue_tasks": overdue_tasks,
        "overdue_count": overdue_count,
        "due_soon_count": due_soon_count,
        "recent_tasks": recent_tasks,
        "todo_pct": todo_pct,
        "doing_pct": doing_pct,
        "done_pct": done_pct,
    }
    return render(request, "tasks/dashboard.html", context)


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Task


@login_required
def task_list(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    tasks = Task.objects.filter(owner=request.user)

    if q:
        tasks = tasks.filter(Q(title__icontains=q) | Q(description__icontains=q))

    if status:
        tasks = tasks.filter(status=status)

    tasks = tasks.order_by("-updated_at")

    paginator = Paginator(tasks, 10)  # 1ページ10件
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "q": q,
        "status": status,
        "status_choices": Task.Status.choices,
    }
    return render(request, "tasks/task_list.html", context)


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    return render(request, "tasks/task_detail.html", {"task": task})


@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            return redirect("tasks:task_detail", pk=task.pk)
    else:
        form = TaskForm()
    return render(request, "tasks/task_form.html", {"form": form})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect("tasks:task_detail", pk=task.pk)
    else:
        form = TaskForm(instance=task)

    return render(request, "tasks/task_form.html", {"form": form})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)

@require_POST
@login_required
def task_done(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.status = Task.Status.DONE
    task.save(update_fields=["status"])
    return redirect("tasks:task_list")
@require_POST
@login_required
def task_undo(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.status = Task.Status.TODO
    task.save(update_fields=["status"])
    return redirect("tasks:task_list")
    
    if request.method == "POST":
        task.delete()
        return redirect("tasks:task_list")
    

    return render(request, "tasks/task_confirm_delete.html", {"task": task})

