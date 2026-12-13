from django.shortcuts import get_object_or_404, render
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, UpdateView
from django.core.paginator import Paginator

from .forms import CommentForm, PostForm
from .mixins import PostAuthorMixin, CommentMixin

from blogicum.constants import POSTS_BY_PAGE
from .models import Category, Comment, Post


User = get_user_model()


def paginate(request, queryset):
    paginator = Paginator(
        queryset.with_details(),
        POSTS_BY_PAGE,
    )
    return paginator.get_page(request.GET.get('page'))


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)

    if request.user == profile_user:
        post_list = profile_user.posts.all()
    else:
        post_list = profile_user.posts(manager='published').all()

    context = {
        'profile': profile_user,
        'page_obj': paginate(request, post_list),
    }
    return render(request, 'blog/profile.html', context)


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    template_name = 'blog/user.html'
    fields = (
        'first_name',
        'last_name',
        'username',
        'email',
    )

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.object.username},
        )


def index(request):
    context = {
        'page_obj': paginate(request, Post.published.all()),
    }
    return render(request, 'blog/index.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    context = {
        'category': category,
        'page_obj': paginate(
            request,
            category.posts(manager='published').all(),
        ),
    }
    return render(request, 'blog/category.html', context)


def post_detail(request, post_id):
    post = get_object_or_404(
        Post.objects.visible(request.user).with_details(),
        pk=post_id,
    )
    context = {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )


class PostUpdateView(
    LoginRequiredMixin,
    PostAuthorMixin,
    UpdateView,
):
    model = Post
    pk_url_kwarg = 'post_id'
    form_class = PostForm
    template_name = 'blog/create.html'

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.pk},
        )


class PostDeleteView(
    LoginRequiredMixin,
    PostAuthorMixin,
    DeleteView,
):
    model = Post
    pk_url_kwarg = 'post_id'
    template_name = 'blog/create.html'

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )


class CommentCreateView(LoginRequiredMixin, CreateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/detail.html'

    def get_post(self):
        return get_object_or_404(
            Post.objects.visible(self.request.user),
            pk=self.kwargs['post_id'],
        )

    def form_valid(self, form):
        form.instance.post = self.get_post()
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']},
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.get_post()
        context['post'] = post
        context['comments'] = post.comments.select_related('author')
        return context


class CommentUpdateView(
    LoginRequiredMixin,
    CommentMixin,
    UpdateView,
):
    form_class = CommentForm


class CommentDeleteView(
    LoginRequiredMixin,
    CommentMixin,
    DeleteView,
):
    pass
