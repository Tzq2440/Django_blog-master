from django.urls import path
from . import views

urlpatterns = [
    path("", views.PostList.as_view(), name="home"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    #path("<slug:slug>/", views.PostDetail.as_view(), name="post_detail"),
    path("<slug:slug>/", views.post_detail, name="post_detail"),
    
    path('user/<str:username>/post/add', views.add_post, name='add_post'),
    path('user/<str:username>/posts', views.user_posts, name='user_posts'),
    path('user/<str:username>/post/<slug:slug>/edit/', views.edit_draft, name='edit_draft'),
    path('user/<str:username>/post/<slug:slug>/delete/', views.delete_post, name='delete_post'),
]