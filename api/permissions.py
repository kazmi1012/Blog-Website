from rest_framework.permissions import SAFE_METHODS, BasePermission

from posts.models import Comment


##### same idea as AuthorRequiredMixin on the website, but for the API
##### anyone can read, but only the owner can edit or delete
class IsAuthorOrReadOnly(BasePermission):
    message = 'You can only edit or delete your own posts and comments.'

    ##### this runs for one object, after the view finds it with get_object()
    def has_object_permission(self, request, view, obj):
        # SAFE_METHODS are GET, HEAD and OPTIONS, they dont change anything
        if request.method in SAFE_METHODS:
            return True

        # the owner is called 'user' in Comment and 'author' in post
        owner = obj.user if isinstance(obj, Comment) else obj.author
        return owner == request.user
