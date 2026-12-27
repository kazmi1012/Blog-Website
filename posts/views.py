from pydoc import html

from django.shortcuts import render
from django.http import HttpResponse, HttpResponseNotFound, HttpResponseRedirect, Http404, request
from django.urls import reverse, reverse_lazy
from .models import post as Post, Tag, Category
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator
from .form import CommentForm, PostForm
from django.db.models import Q
from django.contrib.auth.views import redirect_to_login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
# Create your views here.

class HomeView(ListView):
    model = Post
    template_name ='posts/index.html'
    context_object_name = 'posts'
    ordering = ['-id']
    paginate_by =4  


class PostView(DetailView):
    model = Post
    template_name = 'posts/post.html'
    context_object_name = 'post_dict'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
       
        if 'form' not in context:
            context['form'] = CommentForm()
        context['comments'] =self.object.comment_set.all()
        return context

    def post(self, request, pk):
        ##### BUG FIX 1: this check was missing, so commenting without login gave a 500 error
        ##### request.user is AnonymousUser when not logged in, but comment.user needs a real User
        ##### now we send them to the login page
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())

        self.object = self.get_object()
        form = CommentForm(request.POST)
        ##### BUG FIX 2 (part 2): original code:
        # if form.is_valid:
        ##### without () we dont call the method, and a method itself is always True
        ##### so an empty comment also went to form.save() and gave a 500 error
        if form.is_valid():
            comment= form.save(commit=False)
            comment.post = self.object
            comment.user = request.user
            comment.save()
            posturl = reverse('post', args=[self.object.id])
            return HttpResponseRedirect(posturl)

        ##### BUG FIX 2 (part 3): there was no code here for a form which is not valid
        ##### a view must always return a response, so we show the page again with the errors
        return self.render_to_response(self.get_context_data(form=form))

    
class AuthorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().author == self.request.user


##### the mixin must come before CreateView, so the login check runs first
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'posts/post_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(AuthorRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'posts/post_form.html'


##### GET shows the "are you sure" page and POST deletes the post
class PostDeleteView(AuthorRequiredMixin, DeleteView):
    model = Post
    template_name = 'posts/post_confirm_delete.html'
    ##### reverse_lazy cause the urls are not loaded yet when Python reads this class
    success_url = reverse_lazy('home')


def id_redirect(request, id):

    url = reverse('post', args=[id])
    return HttpResponseRedirect(url)


def Tags(request, id):
     ##### BUG FIX 4: original code:
     # tag = Tag.objects.get(id=id)
     ##### get() raises DoesNotExist if there is no such tag, and that gave a 500 error
     ##### get_object_or_404 shows the 404 page instead
     tag = get_object_or_404(Tag, id=id)
     return render(request, 'posts/tags.html', {'tags':tag.post_set.all()})

##### NEW: shows all posts of one category, newest first
def category_posts(request, id):
     category = get_object_or_404(Category, id=id)
     return render(request, 'posts/category.html', {'category': category, 'posts': category.posts.order_by('-id')})

def all_tags(request):
     tag = Tag.objects.all()
     return render(request, 'posts/all_tags.html', {'tags': tag})


########## cause we are using class base View (ListView) #######
# def search(request):
#     query = request.GET.get('query',None)
#     posts = Post.objects.filter(Q(post_title__icontains=query) | Q(post_content__icontains=query))
#     paginator = Paginator(posts, 4)      /// we dont need to write all these code on clas base view paginated by =4 is enough but it has defult object which is "page_obj"
#     page_number = request.GET.get('p',1)
#     page_obj = paginator.get_page(page_number)

#     return render(request, 'posts/search.html', {'posts':page_obj, 'query':query, 'total': posts.count()})


class SearchView(ListView):
    model = Post
    template_name = 'posts/search.html'
    context_object_name ='posts'
    paginate_by = 4

    def get_queryset(self):
        query = self.request.GET.get('query', None)
        ##### BUG FIX 3: original code:
        # if query is not None:
        #     posts = Post.objects.filter(Q(post_title__icontains=query) | Q(post_content__icontains=query))
        #     return posts
        ##### if we open /search/ without a query, this returned None and the paginator cant count None, so it gave a 500 error
        ##### get_queryset should always return a queryset, and none() is an empty queryset
        ##### we also added order_by('-id') so the newest posts come first and the pages stay in the same order
        if query is None:
            return Post.objects.none()
        return Post.objects.filter(
            Q(post_title__icontains=query) | Q(post_content__icontains=query)
        ).order_by('-id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('query')
        return context