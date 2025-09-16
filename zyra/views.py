
from django.shortcuts import render,redirect
from django.contrib.auth import authenticate
from django.contrib import messages
from django.contrib.auth import login,logout
from.forms import RegisterForm
from.forms import EmailLoginForm
from django.contrib.auth.decorators import login_required
from .models import Story,Post,CustomUser,Profile
from.forms import StoryForm,PostForm,ProfileForm
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.contrib.auth import get_user_model
from .models import Post, Comment
from .models import Notification
from .models import Conversation, Message
from .forms import MessageForm
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from django.core.files.base import ContentFile
import os
from django.conf import settings
# Create your views here.
def index(request):
    return render(request, 'index.html')

def signup(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()  # saves CustomUser
            # Attach backend explicitly to avoid multiple backends error
            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)  # logs in user
            return redirect('login')  # or redirect to dashboard/homepage
    else:
        form = RegisterForm()
    return render(request, "signup.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)  
            return redirect("home")
        else:
            messages.error(request, "Invalid email or password")

    return render(request, "login.html")

def logout_view(request):
    logout(request)
    return redirect("login")   
@login_required
def home(request):
    if request.method == "POST":
        if "story_submit" in request.POST:
            files = request.FILES.getlist("media")
            for f in files:
                Story.objects.create(user=request.user, media=f)
            return redirect("home")

        if "post_submit" in request.POST:
            content = request.POST.get("content", "")
            media = request.FILES.get("media")
            Post.objects.create(user=request.user, content=content, media=media)
            return redirect("home")

    cutoff = timezone.now() - timedelta(hours=24)

    # ✅ Get all profiles this user follows
    try:
        following_profiles = request.user.following.all()   # gives you Profile objects
        following_users = [p.user for p in following_profiles]
    except Profile.DoesNotExist:
        following_users = []

    stories = Story.objects.filter(
        created_at__gte=cutoff,
        user__in=list(following_users) + [request.user]
    ).order_by("-created_at")

    posts = Post.objects.all().order_by("-created_at")

    return render(request, "home.html", {
        "stories": stories,
        "posts": posts,
    })



@login_required
def post(request):
    if request.method =='POST':
        form=PostForm(request.POST,request.FILES)
        if form.is_valid():
            post=form.save(commit=False)
            post.user=request.user
            post.save()
            return redirect('home')
    else:
        form=PostForm()
    return render(request, 'post.html', {'form':form})

@login_required
def notification(request):
    notifications = request.user.notifications.all().order_by('-timestamp')
    
    # Mark all as read
    notifications.update(is_read=True)

    return render(request, 'notification.html', {
        'notifications': notifications
    })

def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    return render(request, 'post_detail.html', {'post': post})


@login_required
def my_profile_redirect(request):
    return redirect("profile", email=request.user.email)


@login_required

def profile(request, email):
    profile_user = get_object_or_404(CustomUser, email=email)

    # Ensure profile exists for this user
    profile, created = Profile.objects.get_or_create(user=profile_user)

    posts = profile_user.posts.all().order_by("-created_at")
    stories = profile_user.stories.all().order_by("-created_at")

    return render(request, "profile.html", {
        "profile_user": profile_user,
        "profile": profile,
        "posts": posts,
        "stories": stories,
    })
@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("profile", email=request.user.email)
    else:
        form = ProfileForm(instance=profile)

    return render(request, "edit_profile.html", {"form": form})


@login_required
def story_detail(request, story_id):
    story = get_object_or_404(Story, id=story_id)
    return render(request, "story_detail.html", {"story": story})

@login_required
def delete_story(request, story_id):
    story = get_object_or_404(Story, id=story_id, user=request.user)  # only allow owner
    if request.method == "POST":
        story.delete()
        return redirect("home")
    return redirect("home")



User = get_user_model()

def explore_search(request):
    query = request.GET.get('q', '') 
    user_results = []
    post_results = []
    if query:
        user_results = User.objects.filter(email__icontains=query)
        post_results = Post.objects.filter(content__icontains=query).select_related('user')
    context = {
        'query': query,
        'user_results': user_results,
        'post_results': post_results,
    }
    return render(request, 'explore.html', context)

@login_required
def my_profile_redirect(request):
    return redirect('profile', email=request.user.email)

@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
        if post.user != request.user:
            Notification.objects.create(
                recipient=post.user,
                actor=request.user,
                notification_type="like",
                post=post
            )
    return redirect('post_detail', post_id=post.id)


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            # Save comment
            comment = Comment.objects.create(
                post=post,
                user=request.user,
                content=content
            )

            if post.user != request.user:
                Notification.objects.create(
                    recipient=post.user,
                    actor=request.user,
                    notification_type="reply",
                    post=post
                )
    return redirect('home')

@login_required
def share_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    User = get_user_model()

    if request.method == "POST":
        receiver_id = request.POST.get("receiver")
        if not receiver_id:
            messages.error(request, "Please select a user to share with.")
            return redirect("share_post", post_id=post.id)

        try:
            receiver = User.objects.get(id=receiver_id)
        except (User.DoesNotExist, ValueError):
            messages.error(request, "Selected user does not exist.")
            return redirect("share_post", post_id=post.id)

        # ✅ Find or create a conversation between sender and receiver
        conversation = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=receiver
        ).first()
        
        if not conversation:
            conversation = Conversation.objects.create()
            conversation.participants.add(request.user, receiver)

        # Now create the message
        Message.objects.create(
            conversation=conversation,
            sender=request.user,
            receiver=receiver,
            post=post
        )
        messages.success(request, f"Post shared with {receiver.email}.")
        return redirect("inbox")

    users = User.objects.exclude(id=request.user.id)
    return render(request, "share_post.html", {"post": post, "users": users})

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)  # Only allow owner
    if request.method == "POST":
        post.delete()
        return redirect('profile', email=request.user.email)
    return redirect('profile', email=request.user.email)



@login_required
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    messages = conversation.messages.all().order_by("timestamp")

    # Mark messages as read (for messages from the other user)
    conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    if request.method == "POST":
        text = request.POST.get("text")
        if text:
            other_user = conversation.participants.exclude(id=request.user.id).first()
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                receiver=other_user,
                content=text
            )
            # bump updated_at
            conversation.save()
            return redirect("conversation_detail", conversation_id=conversation.id)

    return render(request, "conversation_detail.html", {
        "conversation": conversation,
        "messages": messages
    })
@login_required
def toggle_follow(request, email):
    target_user = get_object_or_404(CustomUser, email=email)
    if target_user != request.user:
        profile = target_user.profile
        if request.user in profile.followers.all():
            profile.followers.remove(request.user)
        else:
            profile.followers.add(request.user)
    return redirect("profile", email=email)

@login_required
def inbox(request):
    conversations = (
        Conversation.objects.filter(participants=request.user)
        .annotate(
            unread_count=Count(
                "messages",
                filter=Q(messages__receiver=request.user, messages__is_read=False),
            )
        )
        .prefetch_related("participants")  # optimize query
    )

    # Attach other_user manually for each conversation
    for conv in conversations:
        conv.other_user = conv.get_other_participant(request.user)

        # Debugging (you can remove after testing)
        print(
            f"Conversation {conv.id} "
            f"Participants: {[u.email for u in conv.participants.all()]} "
            f"Other user: {conv.other_user.email if conv.other_user else 'None'}"
        )

    return render(request, "inbox.html", {"conversations": conversations})



@login_required
def send_message(request, email):
    recipient = get_object_or_404(User, email=email)

    # Look for an existing conversation with both participants
    conversation = (
        Conversation.objects.filter(participants=request.user)
        .filter(participants=recipient)
        .first()
    )

    if not conversation:
        # Create new conversation if none exists
        conversation = Conversation.objects.create()
        conversation.participants.add(request.user, recipient)

    return redirect("conversation_detail", conversation.id)


