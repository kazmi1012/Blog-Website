from django.contrib import admin
from .models import post, Comment, Tag, Category


# Register your models here.
# admin.site.register(post)
@admin.register(post)

class postAdmin(admin.ModelAdmin):
    list_display = ['id', 'post_title', 'category', 'published_date']
    list_display_links = ['id', 'post_title']    
    list_filter = ['published_date', 'category']
    search_fields = ['post_title']

admin.site.register(Comment)

admin.site.register(Tag)

admin.site.register(Category)
