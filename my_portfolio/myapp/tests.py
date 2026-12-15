from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogViewsTests(TestCase):
    def setUp(self):
        self.post = BlogPost.objects.create(
            title='A published story',
            excerpt='A short summary',
            body='The full article body.',
            published=True,
        )
        self.draft = BlogPost.objects.create(
            title='A private draft',
            excerpt='Not for public view',
            body='Draft content.',
        )

    def test_public_blog_lists_only_published_articles(self):
        response = self.client.get(reverse('blog'))

        self.assertContains(response, self.post.title)
        self.assertNotContains(response, self.draft.title)

    def test_draft_detail_is_hidden_from_public(self):
        response = self.client.get(reverse('blog_article', args=[self.draft.slug]))

        self.assertEqual(response.status_code, 404)

    def test_only_superusers_can_create_articles(self):
        response = self.client.post(reverse('blog_create'), {
            'title': 'Unauthorized article',
            'excerpt': 'Summary',
            'body': 'Story',
        })

        self.assertEqual(response.status_code, 302)
        self.assertFalse(BlogPost.objects.filter(title='Unauthorized article').exists())

    def test_superuser_can_publish_article_with_publisher_and_timestamp(self):
        user = get_user_model().objects.create_superuser(
            username='editor',
            email='editor@example.com',
            password='test-password',
        )
        self.client.force_login(user)

        response = self.client.post(reverse('blog_create'), {
            'title': 'A new published article',
            'excerpt': 'A summary',
            'body': 'The complete story.',
            'published': 'on',
        })

        post = BlogPost.objects.get(title='A new published article')
        self.assertRedirects(response, reverse('blog'))
        self.assertTrue(post.published)
        self.assertIsNotNone(post.published_at)
        self.assertEqual(post.publisher, user)
