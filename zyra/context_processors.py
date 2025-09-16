from .models import Notification
from .models import Message

def unread_notifications_count(request):
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
        return {'unread_count': unread_count}
    return {'unread_count': 0}

def unread_messages_count(request):
    if request.user.is_authenticated:
        return {
            "unread_messages_count": Message.objects.filter(
                receiver=request.user, is_read=False
            ).count()
        }
    return {"unread_messages_count": 0}