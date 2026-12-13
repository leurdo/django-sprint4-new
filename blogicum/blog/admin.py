from django.contrib import admin

from .models import Category, Comment, Location, Post
from blogicum.constants import ADMIN_LIST_PER_PAGE


class PublishedModelAdmin(admin.ModelAdmin):
    list_filter = ('is_published',)
    list_editable = ('is_published',)
    readonly_fields = ('created_at',)
    list_per_page = ADMIN_LIST_PER_PAGE


@admin.register(Category)
class CategoryAdmin(PublishedModelAdmin):
    list_display = (
        'title',
        'slug',
        'is_published',
        'created_at',
    )
    search_fields = ('title', 'description', 'slug')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('title',)


@admin.register(Location)
class LocationAdmin(PublishedModelAdmin):
    list_display = (
        'name',
        'is_published',
        'created_at',
    )
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Post)
class PostAdmin(PublishedModelAdmin):
    list_display = (
        'title',
        'author',
        'category',
        'location',
        'pub_date',
        'is_published',
    )
    list_filter = (
        'is_published',
        'category',
        'location',
        'pub_date',
    )
    search_fields = (
        'title',
        'text',
        'author__username',
    )
    ordering = ('-pub_date',)
    date_hierarchy = 'pub_date'
    list_select_related = ('author', 'category', 'location')
    autocomplete_fields = ('author', 'category', 'location')
    empty_value_display = 'Не указано'
    save_on_top = True


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        '__str__',
        'post',
        'author',
        'created_at',
    )
    search_fields = (
        'text',
        'author__username',
        'post__title',
    )
    list_select_related = ('post', 'author')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
