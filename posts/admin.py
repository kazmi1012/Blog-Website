from django.contrib import admin
from .models import post, Comment,Tag


# Register your models here.
# admin.site.register(post)
@admin.register(post)

class postAdmin(admin.ModelAdmin):
    list_display = ['id', 'post_title', 'published_date']
    list_display_links = ['id', 'post_title']    
    list_filter = ['published_date']
    search_fields = ['post_title']

admin.site.register(Comment)

admin.site.register(Tag)