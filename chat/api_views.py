"""
REST API — served at /api/
  GET  /api/messages/          → last 50 messages (JSON)
  POST /api/messages/          → save a message (JSON)
  GET  /api/online/            → currently online users (in-memory)
"""
from rest_framework import serializers, generics, views, status
from rest_framework.response import Response
from .models import Message
from . import online_store   # simple in-memory online-user registry


# ── Serializer ────────────────────────────────────────────────────────────────
class MessageSerializer(serializers.ModelSerializer):
    timestamp = serializers.SerializerMethodField()

    class Meta:
        model  = Message
        fields = ['id', 'username', 'content', 'timestamp']

    def get_timestamp(self, obj):
        return obj.timestamp.strftime('%H:%M')


# ── /api/messages/ ─────────────────────────────────────────────────────────────
class MessageListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  → returns last 50 messages
    POST → body: { "username": "alice", "content": "hello" }
    """
    serializer_class = MessageSerializer

    def get_queryset(self):
        return Message.objects.order_by('-timestamp')[:50][::-1]


# ── /api/online/ ───────────────────────────────────────────────────────────────
class OnlineUsersAPIView(views.APIView):
    """
    GET → returns list of currently connected usernames
    """
    def get(self, request):
        return Response({'online': online_store.get_users()})