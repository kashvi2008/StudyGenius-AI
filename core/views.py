from django.contrib.auth.decorators import login_required
from django.shortcuts import render


def home(request):
    return render(request, "index.html")


@login_required
def upload(request):
    return render(request, "upload.html")


def result(request):
    return render(request, "result.html")


def planner(request):
    return render(request, "planner.html")


def about(request):
    return render(request, "about.html")
