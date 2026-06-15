from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Post, Comment
import bleach

class RegisterForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('comment',)
        
        widgets = {
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Type your comment...'}),
        }
        
    def clean_comment(self):
        comment = self.cleaned_data.get("comment")
        
        if len(comment) < 10:
            raise forms.ValidationError("Comment must be at least 10 characters long.")
        
        if len(comment) > 255:
            raise forms.ValidationError("Comment cannot exceed 255 characters.")
        
        comment = bleach.clean(comment, tags=[], strip=True)
        
        return comment
        


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # Only expose fields the user needs to fill out manually
        fields = ('title', 'content', 'status')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter post title...'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'Write your story here...'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
        
    def clean_title(self):
        title = self.cleaned_data.get('title')
        
        # Enforce a minimum length requirement
        if len(title.strip()) < 5:
            raise forms.ValidationError("The title is too short. It must be at least 5 characters long.")
            
        # Check for duplicate titles in the database
        # Exclude the current post instance so editing an existing post doesn't throw an error
        title_exists = Post.objects.filter(title__iexact=title).exclude(pk=self.instance.pk).exists()
        if title_exists:
            raise forms.ValidationError("A post with this exact title already exists. Please choose a unique title.")
            
        return title

    def clean_content(self):
        content = self.cleaned_data.get('content')
        
        # Prevent ultra-short, low-quality filler text
        word_count = len(content.split())
        if word_count < 10:
            raise forms.ValidationError(f"Your content is too short ({word_count} words). Please write at least 10 words.")
            
        return content
