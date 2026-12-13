from django.db import models
from django.utils import timezone


class PostQuerySet(models.QuerySet):

    def visible(self, user=None):
        conditions = models.Q(
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True,
        )

        if user is not None and user.is_authenticated:
            conditions |= models.Q(author=user)

        return self.filter(conditions)

    def with_details(self):
        return self.select_related(
            'author',
            'category',
            'location',
        ).annotate(
            comment_count=models.Count('comments'),
        ).order_by('-pub_date')


class PublishedPostManager(models.Manager.from_queryset(PostQuerySet)):

    def get_queryset(self):
        return super().get_queryset().visible()
