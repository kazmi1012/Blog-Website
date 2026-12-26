from pydoc import html

from django.shortcuts import render
from django.http import HttpResponse, HttpResponseNotFound, HttpResponseRedirect, Http404, request
from django.urls import reverse, reverse_lazy
from .models import post as Post,Tag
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

# posts = [
#     {
#         "id": 1,
#         "tittle": "BV ley garyo scam",
#         "content": "lorem ipsum dolor sit amet, qua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.",

#     },

#     {
#         "id": 2,
#         "tittle": "Bv ley garda bank freez vayo",
#         "content": "lorem ipsum dolor sit amet, . Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.",
#     },
#     {
#         "id": 3,
#         "tittle": "BV ley paisa nikalna diyeana",
#         "content": "lorem ipsum dolor sit amet,. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.",
#     },
# ]


####### Cause we  are using Class Base View (ListView)#######
# def home(request):
    # html = " "
    # for post in posts:
        # html += f"<h1>{post['id']} - {post['tittle']}</h1><p>{post['content']}</p>"      this is the same as the code below but it is more readable and easier to understand
                                                                                            #  and we use multi line string to use multiple lines of code
    
    #     html += f'''                                                
    #         <div>
    #         <a href="/post/{post['id']}/">
    #         <h1>{post['id']} - {post['tittle']}</h1> </a>
    #         <p>{post['content']}</p>
    #         </div>
        
    # '''
    # return HttpResponse(html)    this works for small projects but for large projects we use templates because it is more readable and easier to understand

   
    
    
    # all_posts = Post.objects.all().order_by('-id')
    # paginator = Paginator(all_posts, 4)
    # page_number = request.GET.get('p', 1) 
    # page_obj = paginator.get_page(page_number)
    # # print(all_posts)
    # return render(request, 'posts/index.html', {"posts": page_obj, 'total': all_posts.count()})   # this is the same as the code above but it is more readable and easier to understand

class HomeView(ListView):
    model = Post
    template_name ='posts/index.html'
    context_object_name = 'posts'
    ##### BUG FIX 5: there was no ordering here, so the home page showed the oldest posts first
    ##### the old home function had order_by('-id') but we lost it when we changed to ListView
    ##### the minus sign means descending, so the newest post comes first
    ordering = ['-id']
    paginate_by =4 

     
########## cause we are using class base View (DetailView) #######
# def post(request, id):
    # valid_id = False

    # for post in posts:
    #     if post['id'] == int(id):
    #         post_dict = post
    #         valid_id = True 
    #         break
        
        # if value.isdigit() and post['id'] == int(value):
        #     post_dict = post
        #     valid_id = True
        #     break

           ################ # (if we want to search by id and tittle both then we can use this code) #############

        # if post['tittle'] == value:
        #     post_dict = post
        #     valid_id = True
        #     break   

    # if valid_id:

        # html = f'''
        # <div>

        # <h1>{post_dict['tittle']}</h1>
        # <p>{post_dict['contant']}</p>

        # </div>      we are not using html here cause we are using templetes to render the html
    
        # '''


        # try:
        #     post = Post.objects.get(id=id)
    
        # except:
        #     raise Http404()

       
        # post = get_object_or_404(Post, id=id) ## THIS IS THE SHORTCUT OF TRY AND EXCEPT BLOCK BUT WE HAVE TO IMPORT IT FROM DJANGO.SHORTCUTS
      
            
            
#         if request.method == 'POST':
#             # if user is not logged in we send them to login page cause only logged in user can comment
#             if not request.user.is_authenticated:
#                 return redirect_to_login(request.get_full_path())
#             form = CommentForm(request.POST)
#             if form.is_valid():
#                 comment = form.save(commit=False)
#                 comment.post = post
#                 comment.user = request.user
#                 comment.save()
#                 posturl = reverse('post', args=[id])
#                 return HttpResponseRedirect(posturl)
#         form = CommentForm()  
       
#         return render(request, 'posts/post.html', {'post_dict': post, 'form': form, 'comments': post.comment_set.all()})
# # else:
#     return HttpResponseNotFound("Post not found 404") 
  


class PostView(DetailView):
    model = Post
    template_name = 'posts/post.html'
    context_object_name = 'post_dict'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        ##### BUG FIX 2 (part 1): original code:
        # context['form'] = CommentForm()
        ##### this always made a new blank form, so the errors of a wrong form were lost
        ##### now we make a blank form only if post() did not already give us a form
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
        

##### NEW: create, edit and delete posts #####

##### edit and delete need the same check, so we write it once here and use it in both
##### LoginRequiredMixin: not logged in users go to the login page
##### UserPassesTestMixin: runs test_func, and if it is False the user gets a 403 (not allowed) page
class AuthorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().author == self.request.user


##### the mixin must come before CreateView, so the login check runs first
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'posts/post_form.html'

    ##### this runs when the form is valid. The author is not in the form, so we set it here before saving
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
    # url = reverse('post', args=[value])
    # return HttpResponseRedirect(/post/{id}/)   we dont use this because it is hard coded and if we change the url in the future we have to change it in all the places where we have used it
    return HttpResponseRedirect(url)


def Tags(request, id):
     ##### BUG FIX 4: original code:
     # tag = Tag.objects.get(id=id)
     ##### get() raises DoesNotExist if there is no such tag, and that gave a 500 error
     ##### get_object_or_404 shows the 404 page instead
     tag = get_object_or_404(Tag, id=id)
     return render(request, 'posts/tags.html', {'tags':tag.post_set.all()})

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