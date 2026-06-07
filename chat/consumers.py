"""
WebSocket Consumer — handles real-time chat via Django Channels.

Flow:
  connect()    → join group "chat_room", announce presence
  receive()    → save message to DB, broadcast to group
  disconnect() → remove from online store, announce departure
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from . import online_store
from .models import Message

ROOM_GROUP = 'chat_room'


class ChatConsumer(AsyncWebsocketConsumer):

    # ── Lifecycle ─────────────────────────────────────────────────────────
    async def connect(self):
        self.username = self.scope['url_route']['kwargs']['username']

        # Reject duplicate usernames
        if online_store.is_online(self.username):
            await self.accept()
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'"{self.username}" is already connected.'
            }))
            await self.close()
            return

        online_store.add(self.username)
        await self.channel_layer.group_add(ROOM_GROUP, self.channel_name)
        await self.accept()

        # Send message history to the newcomer
        history = await self.get_history()
        for msg in history:
            await self.send(text_data=json.dumps({
                'type': 'history',
                **msg
            }))

        # Announce join to everyone
        await self.channel_layer.group_send(ROOM_GROUP, {
            'type': 'system_event',
            'message': f'{self.username} joined the chat',
            'online': online_store.get_users(),
        })

    async def disconnect(self, code):
        online_store.remove(self.username)
        await self.channel_layer.group_discard(ROOM_GROUP, self.channel_name)
        await self.channel_layer.group_send(ROOM_GROUP, {
            'type': 'system_event',
            'message': f'{self.username} left the chat',
            'online': online_store.get_users(),
        })

    # ── Receive from browser ─────────────────────────────────────────────
    async def receive(self, text_data):
        data    = json.loads(text_data)
        content = data.get('content', '').strip()
        if not content:
            return

        # Persist to SQLite via Django ORM
        msg = await self.save_message(self.username, content)

        # Broadcast to all in the group
        await self.channel_layer.group_send(ROOM_GROUP, {
            'type':      'chat_message',
            'id':        msg['id'],
            'username':  msg['username'],
            'content':   msg['content'],
            'timestamp': msg['timestamp'],
        })

    # ── Group event handlers (called by channel layer) ───────────────────
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type':      'message',
            'id':        event['id'],
            'username':  event['username'],
            'content':   event['content'],
            'timestamp': event['timestamp'],
        }))

    async def system_event(self, event):
        await self.send(text_data=json.dumps({
            'type':    'system',
            'message': event['message'],
            'online':  event['online'],
        }))

    # ── DB helpers (sync → async) ────────────────────────────────────────
    @database_sync_to_async
    def save_message(self, username, content):
        msg = Message.objects.create(username=username, content=content)
        return msg.to_dict()

    @database_sync_to_async
    def get_history(self):
        msgs = Message.objects.order_by('-timestamp')[:50][::-1]
        return [m.to_dict() for m in msgs]