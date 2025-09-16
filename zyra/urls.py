from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('home/', views.home, name='home'),
    path('post/', views.post, name='post'),
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('post/<int:post_id>/like/', views.like_post, name='like_post'),
    path('post/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('post/<int:post_id>/share/', views.share_post, name='share_post'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),

    path('story/<int:story_id>/', views.story_detail, name='story_detail'),
    path('story/<int:story_id>/delete/', views.delete_story, name='delete_story'),

    path('notification/', views.notification, name='notification'),
    path('explore/', views.explore_search, name='explore'),

    path('profile/', views.my_profile_redirect, name='my_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:email>/', views.profile, name='profile'),
    path('profile/<str:email>/follow/', views.toggle_follow, name='toggle_follow'),

    # ✅ Only keep the new messaging system
    path('inbox/', views.inbox, name='inbox'),
    path('messages/<int:conversation_id>/', views.conversation_detail, name='conversation_detail'),

    # Password reset views
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    path("messages/send/<str:email>/", views.send_message, name="send_message"),
]
