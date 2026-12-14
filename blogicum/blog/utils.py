from django.core.paginator import Paginator
from django.db.models import Q

from core.constants import POSTS_BY_PAGE
from .models import Post
from .managers import published_conditions


def paginate(request, queryset):
    paginator = Paginator(queryset, POSTS_BY_PAGE)
    return paginator.get_page(request.GET.get('page'))


def get_visible_posts(user):
    return Post.objects.filter(
        Q(author__username=user.username)
        | published_conditions()
    )
