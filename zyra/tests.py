from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class CustomUserTests(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(email="test@example.com", password="pass123")
        self.assertEqual(user.email, "test@example.com")
        self.assertTrue(user.check_password("pass123"))
        self.assertFalse(user.is_staff)

    def test_create_superuser(self):
        admin = User.objects.create_superuser(email="admin@example.com", password="admin123")
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_email_required(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="pass123")



from zyra.models import Profile

User = get_user_model()

class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="user@example.com", password="pass123")

    def test_profile_creation(self):
        profile = self.user.profile  
        profile.bio = "Hello World"
        profile.save()
        self.assertEqual(profile.bio, "Hello World")

    def test_followers_following(self):
        u1 = self.user
        u2 = User.objects.create_user(email="user2@example.com", password="pass123")

        profile1 = u1.profile
        profile2 = u2.profile

        profile1.followers.add(u2)

        self.assertEqual(profile1.total_followers(), 1)
        self.assertEqual(profile2.total_following(), 1)



from zyra.models import Post

User = get_user_model()

class PostTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="poster@example.com", password="pass")

    def test_post_creation_and_likes(self):
        post = Post.objects.create(user=self.user, content="Hello Post")
        self.assertEqual(str(post), f"Post by {self.user.email}")
        self.assertEqual(post.total_likes(), 0)

        liker = User.objects.create_user(email="liker@example.com", password="pass")
        post.likes.add(liker)
        self.assertEqual(post.total_likes(), 1)


from zyra.models import Post, Comment

User = get_user_model()

class CommentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="cuser@example.com", password="pass")
        self.post = Post.objects.create(user=self.user, content="A post")

    def test_comment_creation(self):
        comment = Comment.objects.create(post=self.post, user=self.user, content="Nice one")
        self.assertIn("Comment by", str(comment))
        self.assertEqual(comment.post, self.post)


from zyra.models import Conversation, Message, Post

User = get_user_model()

class ConversationTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(email="u1@example.com", password="pass")
        self.u2 = User.objects.create_user(email="u2@example.com", password="pass")
        self.conv = Conversation.objects.create()
        self.conv.participants.set([self.u1, self.u2])

    def test_conversation_participants(self):
        self.assertIn(self.u1, self.conv.participants.all())
        self.assertEqual(self.conv.get_other_participant(self.u1), self.u2)

    def test_message_with_post(self):
        post = Post.objects.create(user=self.u1, content="Shared Post")
        msg = Message.objects.create(
            conversation=self.conv,
            sender=self.u1,
            receiver=self.u2,
            post=post
        )
        self.assertIn("shared a post", str(msg))


from zyra.models import Notification, Post

User = get_user_model()

class NotificationTests(TestCase):
    def setUp(self):
        self.actor = User.objects.create_user(email="actor@example.com", password="pass")
        self.recipient = User.objects.create_user(email="recipient@example.com", password="pass")
        self.post = Post.objects.create(user=self.actor, content="Some post")

    def test_notification_creation(self):
        notif = Notification.objects.create(
            recipient=self.recipient,
            actor=self.actor,
            notification_type="like",
            post=self.post
        )
        self.assertIn("like", str(notif))
        self.assertEqual(notif.recipient, self.recipient)


