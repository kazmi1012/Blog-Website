import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from posts.models import Comment, Tag, post as Post


class AuthApiTests(APITestCase):
    def setUp(self):
        cache.clear()  # login tries are counted in the cache, so start every test from 0
        self.data = {
            'username': 'alice', 'email': 'alice@example.com',
            'first_name': 'Alice', 'last_name': 'Smith', 'password': 'pass12345!',
        }

    def test_register_hashes_password_and_does_not_return_it(self):
        response = self.client.post(reverse('api-register'), self.data)
        self.assertEqual(response.status_code, 201)
        self.assertNotIn('password', response.data)
        self.assertTrue(User.objects.get().check_password('pass12345!'))

    def test_register_rejects_wrong_data(self):
        User.objects.create_user('bob', password='pass12345!')
        for field, value in [('password', '123'), ('username', 'BOB'), ('email', '')]:
            with self.subTest(field=field):
                response = self.client.post(reverse('api-register'), {**self.data, field: value})
                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.data)
        self.assertEqual(User.objects.count(), 1)

    def test_token_works_until_logout(self):
        User.objects.create_user('alice', password='pass12345!')
        login = self.client.post(reverse('api-login'), {'username': 'alice', 'password': 'pass12345!'})
        self.assertEqual(login.status_code, 200)

        self.client.credentials(HTTP_AUTHORIZATION='Token ' + login.data['token'])
        new_post = {'post_title': 'Hi', 'post_content': 'x'}
        self.assertEqual(self.client.post(reverse('api-posts'), new_post).status_code, 201)
        self.assertEqual(self.client.post(reverse('api-logout')).status_code, 204)
        self.assertEqual(self.client.post(reverse('api-posts'), new_post).status_code, 401)

    def test_login_is_blocked_after_5_tries(self):
        wrong = {'username': 'alice', 'password': 'wrong'}
        codes = [self.client.post(reverse('api-login'), wrong).status_code for _ in range(6)]
        self.assertEqual(codes, [400] * 5 + [429])


class BlogApiTestCase(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='pass12345!')
        self.bob = User.objects.create_user('bob', password='pass12345!')
        self.post = Post.objects.create(post_title='Original', post_content='x', author=self.alice)

    def login(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)


class PostApiTests(BlogApiTestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse('api-post', args=[self.post.id])
        self.data = {'post_title': 'Changed', 'post_content': 'new text'}

    def test_anyone_can_read_newest_first(self):
        # this post has no author, like the old posts
        new = Post.objects.create(post_title='New', post_content='x')
        response = self.client.get(reverse('api-posts'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([p['id'] for p in response.data['results']], [new.id, self.post.id])
        self.assertEqual([p['author'] for p in response.data['results']], [None, 'alice'])
        self.assertEqual(self.client.get(self.url).data['post_title'], 'Original')

    def test_search(self):
        Post.objects.create(post_title='Django tips', post_content='x')
        response = self.client.get(reverse('api-posts'), {'search': 'django'})
        self.assertEqual([p['post_title'] for p in response.data['results']], ['Django tips'])

    def test_10_posts_on_a_page(self):
        for i in range(10):
            Post.objects.create(post_title=f'Post {i}', post_content='x')
        response = self.client.get(reverse('api-posts'))
        self.assertEqual(response.data['count'], 11)
        self.assertEqual(len(response.data['results']), 10)

    def test_create_sets_logged_in_user_as_author(self):
        tag = Tag.objects.create(name='python')
        self.login(self.bob)
        # bob tries to send alice as the author, it should be ignored
        response = self.client.post(
            reverse('api-posts'), {**self.data, 'author': 'alice', 'tags': [tag.id]}, format='json')
        self.assertEqual(response.status_code, 201)
        new_post = Post.objects.get(id=response.data['id'])
        self.assertEqual(new_post.author, self.bob)
        self.assertEqual(list(new_post.tags.all()), [tag])

    def test_create_with_image(self):
        picture = BytesIO()
        Image.new('RGB', (1, 1)).save(picture, 'PNG')
        image = SimpleUploadedFile('small.png', picture.getvalue(), content_type='image/png')
        self.login(self.bob)
        # save the image in a temporary folder, not in our real Media folder
        with tempfile.TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            response = self.client.post(reverse('api-posts'), {**self.data, 'post_image': image})
        self.assertEqual(response.status_code, 201)
        self.assertIn('small', response.data['post_image'])

    def test_anonymous_cannot_write(self):
        self.assertEqual(self.client.post(reverse('api-posts'), self.data).status_code, 401)
        self.assertEqual(self.client.put(self.url, self.data).status_code, 401)
        self.assertEqual(self.client.patch(self.url, self.data).status_code, 401)
        self.assertEqual(self.client.delete(self.url).status_code, 401)
        self.assertEqual(Post.objects.get().post_title, 'Original')

    def test_other_user_cannot_edit_or_delete(self):
        self.login(self.bob)
        self.assertEqual(self.client.put(self.url, self.data).status_code, 403)
        self.assertEqual(self.client.patch(self.url, self.data).status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.assertEqual(Post.objects.get().post_title, 'Original')

    def test_author_can_edit_and_delete(self):
        self.login(self.alice)
        self.assertEqual(self.client.patch(self.url, {'post_title': 'Changed'}).status_code, 200)
        self.post.refresh_from_db()
        self.assertEqual(self.post.post_title, 'Changed')
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertEqual(Post.objects.count(), 0)


class CommentApiTests(BlogApiTestCase):
    def setUp(self):
        super().setUp()
        self.comment = Comment.objects.create(comment='first', post=self.post, user=self.alice)
        self.list_url = reverse('api-comments', args=[self.post.id])
        self.url = reverse('api-comment', args=[self.comment.id])

    def test_list_has_only_comments_of_this_post(self):
        other = Post.objects.create(post_title='Other', post_content='x')
        Comment.objects.create(comment='second', post=other, user=self.bob)
        response = self.client.get(self.list_url)
        self.assertEqual([c['comment'] for c in response.data['results']], ['first'])

    def test_create_sets_user_and_post(self):
        self.assertEqual(self.client.post(self.list_url, {'comment': 'hi'}).status_code, 401)
        self.login(self.bob)
        self.assertEqual(self.client.post(self.list_url, {'comment': 'hi'}).status_code, 201)
        comment = Comment.objects.get(comment='hi')
        self.assertEqual((comment.user, comment.post), (self.bob, self.post))

    def test_missing_post_gives_404(self):
        self.login(self.bob)
        url = reverse('api-comments', args=[999])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, {'comment': 'hi'}).status_code, 404)

    def test_only_owner_can_edit_or_delete(self):
        self.login(self.bob)
        self.assertEqual(self.client.patch(self.url, {'comment': 'bad'}).status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.login(self.alice)
        self.assertEqual(self.client.patch(self.url, {'comment': 'edited'}).status_code, 200)
        self.assertEqual(self.client.delete(self.url).status_code, 204)


class TagApiTests(APITestCase):
    def test_tags_are_read_only(self):
        Tag.objects.create(name='python')
        response = self.client.get(reverse('api-tags'))
        self.assertEqual([t['name'] for t in response.data['results']], ['python'])
        self.client.force_authenticate(User.objects.create_user('alice'))
        self.assertEqual(self.client.post(reverse('api-tags'), {'name': 'x'}).status_code, 405)
