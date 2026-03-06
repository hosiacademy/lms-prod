# apps/communication/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Message, ChatRoom, ChatParticipant, 
    UserPresence, Notification
)

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')

class ChatRoomSerializer(serializers.ModelSerializer):
    participants = UserSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatRoom
        fields = ('id', 'name', 'description', 'chat_type', 
                 'course_app', 'course_model', 'course_id', 'course_title',
                 'participants', 'last_message', 'unread_count',
                 'created_at', 'updated_at', 'is_archived')
    
    def get_last_message(self, obj):
        if obj.last_message:
            return MessageSerializer(obj.last_message).data
        return None
    
    def get_unread_count(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return Message.objects.filter(
                chat_room=obj,
                seen=False,
                receiver=request.user
            ).count()
        return 0

# ADD THIS MISSING SERIALIZER
class ChatParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    chat_room = ChatRoomSerializer(read_only=True)
    
    class Meta:
        model = ChatParticipant
        fields = ('id', 'user', 'chat_room', 'role', 'joined_at', 
                 'last_read_at', 'is_muted', 'notifications_enabled')

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    receiver = UserSerializer(read_only=True)
    receiver_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='receiver', write_only=True, required=False
    )
    reply_to = serializers.PrimaryKeyRelatedField(
        queryset=Message.objects.all(),
        required=False, allow_null=True,
    )

    class Meta:
        model = Message
        fields = ('id', 'socket_message_id', 'sender', 'receiver', 'receiver_id',
                 'chat_room', 'message', 'message_type', 'attachments',
                 'metadata', 'reply_to', 'is_edited', 'is_deleted',
                 'course_app', 'course_model', 'course_id', 'course_title',
                 'type', 'seen', 'created_at', 'updated_at')
        read_only_fields = ('socket_message_id', 'created_at', 'updated_at')

class UserPresenceSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserPresence
        fields = ('user', 'status', 'last_seen', 'custom_status')

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'user', 'notification_type', 'title', 
                 'message', 'is_read', 'related_message', 
                 'metadata', 'created_at')

class CreateChatRoomSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(required=True)
    room_name = serializers.CharField(required=False, allow_blank=True)