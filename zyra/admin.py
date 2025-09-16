from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Visitor, CustomUser, Story, Post, Comment, Notification,
    Profile, Conversation, Message
)


# -----------------------------
# Visitor Admin
# -----------------------------
@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at")
    search_fields = ("name", "email")


# -----------------------------
# Custom User Admin
# -----------------------------
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ("email", "first_name", "last_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal Info", {"fields": ("first_name", "last_name")}),
        ("Permissions", {
            "fields": (
                "is_staff", "is_active", "is_superuser", "groups", "user_permissions"
            )
        }),
        ("Important dates", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "is_staff", "is_active"),
        }),
    )
    search_fields = ("email",)
    ordering = ("email",)


# -----------------------------
# Story Admin
# -----------------------------
@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "media", "created_at")
    search_fields = ("user__email",)


# -----------------------------
# Post Admin
# -----------------------------
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "content", "created_at", "total_likes")
    search_fields = ("user__email", "content")
    list_filter = ("created_at",)


# -----------------------------
# Comment Admin
# -----------------------------
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "post", "user", "content", "created_at")
    search_fields = ("user__email", "content")
    list_filter = ("created_at",)


# -----------------------------
# Notification Admin
# -----------------------------
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("id", "actor", "recipient", "notification_type", "post", "is_read", "timestamp")
    list_filter = ("notification_type", "is_read", "timestamp")
    search_fields = ("actor__email", "recipient__email", "post__content")
    ordering = ("-timestamp",)


# -----------------------------
# Profile Admin
# -----------------------------
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "bio", "total_followers", "total_following")
    search_fields = ("user__email", "bio")


# -----------------------------
# Conversation Admin
# -----------------------------
@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "updated_at")
    filter_horizontal = ("participants",)


# -----------------------------
# Message Admin
# -----------------------------
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("conversation", "sender", "receiver", "content", "timestamp", "is_read")
    list_filter = ("is_read", "timestamp")
    search_fields = ("sender__email", "receiver__email", "content")
    ordering = ("-timestamp",)
