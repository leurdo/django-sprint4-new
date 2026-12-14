from django.db import models
from django.utils import timezone


def published_conditions():
    return models.Q(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    )


class PostQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(published_conditions())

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
