
from .models import post, Comment, Tag
from django import forms


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        exclude = [
            'post',
            'user'
        ]

        
        widgets = {
            'comment': forms.Textarea(attrs={'class': 'form-control'}),
        }



class PostForm(forms.ModelForm):
    ##### tags are required by default, but we want to allow a post without tags
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = post
        ##### author is not here on purpose. If it was in the form, a user could pick someone else as the author
        ##### we set the author in the view instead
        fields = ['post_title', 'post_content', 'post_image', 'category', 'tags']
        widgets = {
            'post_title': forms.TextInput(attrs={'class': 'form-control'}),
            'post_content': forms.Textarea(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'post_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
