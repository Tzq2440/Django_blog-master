from django.shortcuts import render, redirect, get_object_or_404
from django.views import generic
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from django.http import Http404
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils.text import slugify

from .models import Post
from .forms import RegisterForm, CommentForm, PostForm

class PostList(generic.ListView):
    queryset = Post.objects.filter(status=1).order_by("-created_on")
    template_name = "index.html"
    paginate_by = 3


# class PostDetail(generic.DetailView):
#     model = Post
#     template_name = 'post_detail.html'


class PostList(generic.ListView):
    queryset = Post.objects.filter(status=1).order_by("-created_on")
    template_name = "index.html"
    paginate_by = 3


@login_required(login_url='login')
def post_detail(request, slug):
    template_name = "post_detail.html"
    post = get_object_or_404(Post, slug=slug)
    comments = post.comments.filter(active=True).order_by("-created_on")
    new_comment = None
    
    user = request.user
    
    # Comment posted
    if request.method == "POST":
        # Ensure the user is logged in before checking form validity
        if user.is_authenticated:
            comment_form = CommentForm(data=request.POST)
            
            if comment_form.is_valid():
                # Create Comment object but don't save to database yet
                new_comment = comment_form.save(commit=False)
                
                # Assign the current post to the comment
                new_comment.post = post
                
                # Inject the authenticated user as the comment author
                new_comment.user = user
                
                # Save the comment to the database
                new_comment.save()
                
                return redirect('post_detail', slug=slug)
        else:
            return redirect('login')
    else:
        comment_form = CommentForm()

    return render(
        request,
        template_name,
        {
            "post": post,
            "comments": comments,
            "new_comment": new_comment,
            "comment_form": comment_form,
        },
    )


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


@login_required(login_url='login')
def profile(request):

    return render(
        request,
        "profile.html"
    )
    
    

@login_required(login_url='login')
def add_post(request, username):
    template_name = 'blog/add_post.html'
    
    # Authorization: Prevent users from messing with other users' dynamic paths
    if request.user.username != username:
        raise Http404("You do not have permission to access this user workspace.")
    
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            # Build the object in-memory without saving yet
            new_post = form.save(commit=False)
            
            # AUTOMATED SECURE BINDING:
            new_post.author = request.user # Automatically binds the logged-in session profile
            new_post.slug = slugify(new_post.title) # Generates clean URL-friendly slugs dynamically
            
            new_post.save()
            return redirect('home') # Redirect back to the blog home grid upon completion
    else:
        form = PostForm()
        
    return render(request, template_name, {'form': form})


@login_required(login_url='login')
def user_posts(request, username):
    template_name = 'blog/my_posts.html'
    # Authorization: Prevent users from snooping on other users' private dashboards
    if request.user.username != username:
        raise Http404("You do not have permission to view this workspace dashboard.")
        
    # Filter posts to find ONLY those belonging to the logged-in author
    # We do NOT filter by status here, so both Drafts (0) and Published (1) are fetched!
    my_posts = Post.objects.filter(author=request.user).order_by('-created_on')
    
    return render(request, template_name, {
        'my_posts': my_posts,
        'username': username
    })


@login_required(login_url='login')
def edit_draft(request, username, slug):
    template_name = 'blog/edit_draft.html'
    # Fetch the specific post by its slug 
    post = get_object_or_404(Post, slug=slug)
    
    # Authorization: Validate author identity and workspace routing
    if request.user != post.author or request.user.username != username:
        raise Http404("You do not have permission to edit this post.")
        
    # Authorization: Enforce that ONLY drafts (status=0) can be edited
    if post.status != 0:
        raise Http404("Published posts cannot be edited from this workspace.")

    if request.method == 'POST':
        # Pass instance=post so Django populates the existing database row instead of creating a new one
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            updated_post = form.save(commit=False)
            updated_post.slug = slugify(updated_post.title) # Regenerate slug if title changed 
            updated_post.save()
            return redirect('user_posts', username=request.user.username)
    else:
        # Pre-populate the form with the current post content
        form = PostForm(instance=post)
        
    return render(request, template_name, {'form': form, 'post': post})


@login_required(login_url='login')
def delete_post(request, username, slug):
    template_name = 'blog/confirm_delete.html'
    
    # verify slug is available
    if slug == None:
        raise Http404("You do not have permission to delete this post.")
    
    # Fetch the specific post by slug 
    post = get_object_or_404(Post, slug=slug)
    
    # Authorization: Make sure the logged-in user is the actual owner
    if request.user != post.author or request.user.username != username:
        raise Http404("You do not have permission to delete this post.")
        
    # Handle the destructive deletion safely inside a POST block
    if request.method == 'POST':
        post.delete() # Destroys the row inside your SQLite database file
        return redirect('user_posts', username=request.user.username)
        
    # If a user sends a GET request, send them to a confirmation warning page
    return render(request, template_name, {'post': post})
