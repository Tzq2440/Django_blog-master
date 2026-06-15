from django.test import TestCase

from django.test import SimpleTestCase
from django.urls import reverse


from django.test import TestCase, Client
from django.urls import reverse
from blog.forms import CommentForm
from blog.models import Post, Comment
from django.contrib.auth.models import User

class CommentFormValidationTest(TestCase):
    
    # BLOG_T1: Valid form data should pass
    def test_valid_comment_form(self):
        form = CommentForm(data={
            'comment': 'This is a valid comment that is long enough.'
        })
        self.assertTrue(form.is_valid())

    # BLOG_T2: Comment too short should fail
    def test_body_too_short(self):
        form = CommentForm(data={
            'comment': 'Short'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('comment', form.errors)

    # BLOG_T3: Comment too long should fail
    def test_body_too_long(self):
        form = CommentForm(data={
            'comment': 'A' * 501
        })
        self.assertFalse(form.is_valid())
        self.assertIn('comment', form.errors)


class XSSProtectionTest(TestCase):

    # BLOG_T4: Script tags should be stripped from comment body
    def test_xss_script_tag_stripped(self):
        form = CommentForm(data={
            'comment': 'Hello <script>alert("hacked")</script> world today!'
        })
        self.assertTrue(form.is_valid())
        self.assertNotIn('<script>', form.cleaned_data['comment'])


class CSRFProtectionTest(TestCase):

    # BLOG_T5: Comment form page should load successfully
    def test_post_detail_page_loads(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        post = Post.objects.create(
            title='Test Post',
            slug='test-post',
            content='Test content',
            author=user,
            status=1
        )
        client = Client(enforce_csrf_checks=False)
        client.login(username='testuser', password='testpass')
        url = reverse('post_detail', args=[post.slug])
        response = client.get(url)
        self.assertEqual(response.status_code, 200)

    # BLOG_T6: CSRF token should be present in the form
    def test_csrf_token_present(self):
        user = User.objects.create_user(username='testuser2', password='testpass')
        post = Post.objects.create(
            title='Test Post 2',
            slug='test-post-2',
            content='Test content',
            author=user,
            status=1
        )
        client = Client()
        client.login(username='testuser2', password='testpass')
        url = reverse('post_detail', args=[post.slug])
        response = client.get(url)
        self.assertContains(response, 'csrfmiddlewaretoken')

class PostModelTest(TestCase):

    # BLOG_T7: Post string representation should return the title
    def test_post_string_representation(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        post = Post.objects.create(title="My First Post", slug="my-first-post", content="test content", author=user, status=1)
        self.assertEqual(str(post), "My First Post")

class CommentModelTest(TestCase):

    # BLOG_T8: Comment string representation should include comment text and username
    def test_comment_string_representation(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        post = Post.objects.create(title="My First Post", slug="my-first-post", content="test content", author=user, status=1)
        comment = Comment.objects.create(post=post, user=user, comment="Nice post!")
        expected_str = "Comment Nice post! by testuser"
        self.assertEqual(str(comment), expected_str)

class AuthenticationViewsTest(TestCase):

    # BLOG_T9: Accessing add_post view without login should redirect to login page
    def test_add_post_requires_login(self):
        client = Client()
        url = reverse('add_post', args=['someuser'])
        response = client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/login') or 'login' in response.url)

class PostViewsTest(TestCase):

    # Setup test user and client
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client = Client()
        self.client.login(username='testuser', password='testpass')

    # BLOG_T10: Authenticated user can successfully create a new post
    def test_add_post_view(self):
        url = reverse('add_post', args=['testuser'])
        response = self.client.post(url, {
            'title': 'Test Title that is long enough',
            'content': 'Test content that is also long enough to pass validation.',
            'status': 1
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='Test Title that is long enough').exists())

    # BLOG_T11: Authenticated user can successfully delete a post
    def test_delete_post_view(self):
        post = Post.objects.create(title="To be deleted", slug="to-be-deleted", content="content here", author=self.user, status=1)
        url = reverse('delete_post', args=['testuser', post.slug])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(slug='to-be-deleted').exists())


