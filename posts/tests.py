from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Comment, post as Post


##### testing the comment part, user who is not logged in should not be able to comment
class CommentTests(TestCase):
    def setUp(self):
        self.post = Post.objects.create(post_title='Hello', post_content='World')
        self.url = reverse('post', args=[self.post.id])

    def test_anonymous_comment_redirects_to_login(self):
        response = self.client.post(self.url, {'comment': 'hi'})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)
        self.assertEqual(Comment.objects.count(), 0)

    def test_logged_in_user_can_comment(self):
        user = User.objects.create_user('alice', password='pass12345!')
        self.client.force_login(user)
        response = self.client.post(self.url, {'comment': 'hi'})
        self.assertRedirects(response, self.url)
        self.assertEqual(Comment.objects.get().user, user)

    def test_anyone_can_view_post(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)
