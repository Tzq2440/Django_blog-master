from django.shortcuts import render, redirect
from django.views import generic
from django.contrib.auth.decorators import login_required

from .models import Post
from .forms import RegisterForm


class PostList(generic.ListView):
    queryset = Post.objects.filter(
        status=1
    ).order_by("-created_on")

    template_name = "index.html"
    paginate_by = 3


class PostDetail(generic.DetailView):
    model = Post
    template_name = "post_detail.html"


def register(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")

    else:
        form = RegisterForm()

    return render(
        request,
        "register.html",
        {"form": form}
    )


@login_required
def profile(request):

    return render(
        request,
        "profile.html"
    )
