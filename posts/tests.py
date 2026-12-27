from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, Comment, Tag, post as Post


##### testing the comment part, user who is not logged in should not be able to comment
class CommentTests(TestCase):
    def setUp(self):
        self.post = Post.objects.create(post_title='Hello', post_content='World')
        self.url = reverse('post', args=[self.post.id])

    ##### BUG FIX 1: this test was already here and it was failing before the fix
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

    ##### BUG FIX 2: empty comment should show an error, not crash
    def test_empty_comment_shows_error(self):
        user = User.objects.create_user('alice', password='pass12345!')
        self.client.force_login(user)
        response = self.client.post(self.url, {'comment': ''})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This field is required.')
        self.assertEqual(Comment.objects.count(), 0)

    ##### BUG FIX 6: name of the user should show on the comment
    def test_comment_shows_username(self):
        user = User.objects.create_user('alice', password='pass12345!')
        Comment.objects.create(comment='hi', post=self.post, user=user)
        # we are not logged in here, so the name can only come from the comment
        self.assertContains(self.client.get(self.url), 'alice')

    def test_comment_without_user_shows_anonymous(self):
        Comment.objects.create(comment='hi', post=self.post)
        self.assertContains(self.client.get(self.url), 'Anonymous')


class PostListTests(TestCase):
    def setUp(self):
        self.old = Post.objects.create(post_title='Old post', post_content='x')
        self.new = Post.objects.create(post_title='New post', post_content='x')

    ##### BUG FIX 5: newest post should be first
    def test_home_shows_newest_first(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(list(response.context['posts']), [self.new, self.old])

    def test_search_finds_matching_posts(self):
        response = self.client.get(reverse('search'), {'query': 'old'})
        self.assertEqual(list(response.context['posts']), [self.old])

    ##### BUG FIX 3: /search/ without a query should not crash
    def test_search_without_query_does_not_crash(self):
        response = self.client.get(reverse('search'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['posts']), [])


##### testing the author field of the post
class AuthorTests(TestCase):
    def test_user_posts_gives_only_their_posts(self):
        alice = User.objects.create_user('alice', password='pass12345!')
        post = Post.objects.create(post_title='Mine', post_content='x', author=alice)
        Post.objects.create(post_title='No author', post_content='x')
        self.assertEqual(list(alice.posts.all()), [post])

    def test_post_stays_when_author_is_deleted(self):
        alice = User.objects.create_user('alice', password='pass12345!')
        post = Post.objects.create(post_title='Mine', post_content='x', author=alice)
        alice.delete()
        post.refresh_from_db()
        self.assertIsNone(post.author)


##### BUG FIX 7: editing a post should change updated_date but not published_date
class PostDateTests(TestCase):
    def test_edit_changes_only_updated_date(self):
        post = Post.objects.create(post_title='Hello', post_content='x')
        # update() does not use auto_now, so we can pretend the post is 5 days old
        old_date = timezone.now() - timedelta(days=5)
        Post.objects.filter(id=post.id).update(published_date=old_date, updated_date=old_date)

        post.refresh_from_db()
        post.post_title = 'Edited'
        post.save()

        post.refresh_from_db()
        self.assertEqual(post.published_date, old_date)
        self.assertGreater(post.updated_date, old_date)


##### testing create, edit and delete. Only the author should be able to change a post
class PostManageTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='pass12345!')
        self.bob = User.objects.create_user('bob', password='pass12345!')
        self.post = Post.objects.create(post_title='Original', post_content='x', author=self.alice)
        self.create_url = reverse('post-create')
        self.edit_url = reverse('post-edit', args=[self.post.id])
        self.delete_url = reverse('post-delete', args=[self.post.id])
        self.data = {'post_title': 'Changed', 'post_content': 'new text'}

    def assert_post_not_changed(self):
        self.post.refresh_from_db()  # this also fails if the post was deleted
        self.assertEqual(self.post.post_title, 'Original')

    def test_create_sets_logged_in_user_as_author(self):
        self.client.force_login(self.bob)
        # bob tries to send alice as the author, it should be ignored
        response = self.client.post(self.create_url, {**self.data, 'author': self.alice.id})
        new_post = Post.objects.get(post_title='Changed')
        self.assertRedirects(response, reverse('post', args=[new_post.id]))
        self.assertEqual(new_post.author, self.bob)

    def test_anonymous_goes_to_login(self):
        for url in [self.create_url, self.edit_url, self.delete_url]:
            with self.subTest(url=url):
                response = self.client.post(url, self.data)
                self.assertRedirects(response, f"{reverse('login')}?next={url}")
        self.assertEqual(Post.objects.count(), 1)
        self.assert_post_not_changed()

    def test_author_can_edit(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(self.edit_url), 'Edit Post')
        self.assertRedirects(self.client.post(self.edit_url, self.data), reverse('post', args=[self.post.id]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.post_title, 'Changed')
        self.assertEqual(self.post.author, self.alice)

    def test_author_can_delete(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(self.delete_url), 'Original')
        self.assertRedirects(self.client.post(self.delete_url), reverse('home'))
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_other_user_cannot_edit_or_delete(self):
        self.client.force_login(self.bob)
        for url in [self.edit_url, self.delete_url]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, self.data).status_code, 403)
        self.assert_post_not_changed()

    def test_post_without_author_cannot_be_edited(self):
        old_post = Post.objects.create(post_title='Old', post_content='x')
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(reverse('post-edit', args=[old_post.id])).status_code, 403)

    def test_only_author_sees_edit_button(self):
        url = reverse('post', args=[self.post.id])
        self.assertNotContains(self.client.get(url), self.edit_url)
        self.client.force_login(self.bob)
        self.assertNotContains(self.client.get(url), self.edit_url)
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(url), self.edit_url)


class TagTests(TestCase):
    def test_tag_page_shows_its_posts(self):
        tag = Tag.objects.create(name='python')
        post = Post.objects.create(post_title='Tagged', post_content='x')
        post.tags.add(tag)
        response = self.client.get(reverse('tag', args=[tag.id]))
        self.assertContains(response, 'Tagged')

    ##### BUG FIX 4: a tag which does not exist should give 404, not 500
    def test_missing_tag_gives_404(self):
        response = self.client.get(reverse('tag', args=[999]))
        self.assertEqual(response.status_code, 404)


class CategoryTests(TestCase):
    def setUp(self):
        self.python = Category.objects.create(name='Python')
        self.git = Category.objects.create(name='Git')
        self.post = Post.objects.create(post_title='Snakes', post_content='x', category=self.python)
        Post.objects.create(post_title='Branches', post_content='x', category=self.git)

    def test_menu_links_to_category_pages(self):
        response = self.client.get(reverse('home'))
        for category in [self.python, self.git]:
            self.assertContains(response, f'href="{reverse("category", args=[category.id])}">{category.name}</a>')

    def test_category_page_shows_only_its_posts(self):
        response = self.client.get(reverse('category', args=[self.python.id]))
        self.assertContains(response, 'Snakes')
        self.assertNotContains(response, 'Branches')

    def test_missing_category_gives_404(self):
        self.assertEqual(self.client.get(reverse('category', args=[999])).status_code, 404)

    def test_deleting_category_keeps_the_post(self):
        self.python.delete()
        self.post.refresh_from_db()
        self.assertIsNone(self.post.category)

    def test_user_can_choose_category_for_new_post(self):
        self.client.force_login(User.objects.create_user('alice', password='pass12345!'))
        self.client.post(reverse('post-create'), {'post_title': 'New', 'post_content': 'x', 'category': self.git.id})
        self.assertEqual(Post.objects.get(post_title='New').category, self.git)
