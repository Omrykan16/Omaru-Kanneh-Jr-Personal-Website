from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ('title', 'excerpt', 'body', 'image', 'published')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Article headline'}),
            'excerpt': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'A short introduction to the article'}
            ),
            'body': forms.Textarea(
                attrs={'rows': 12, 'placeholder': 'Write the full story here...'}
            ),
        }
