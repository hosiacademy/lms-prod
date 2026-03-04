// lib/src/core/services/chat_socket_service.dart
import 'dart:async';
import 'package:flutter/foundation.dart';
import '../../data/models/chat_message.dart';

/// Enhanced Socket Service for Real-time Chat
/// Fully utilizes Socket.IO for community and direct messaging
class ChatSocketService {
  static final ChatSocketService _instance = ChatSocketService._private();
  factory ChatSocketService() => _instance;
  ChatSocketService._private();

  // Connection state
  bool _isConnected = false;
  bool get isConnected => _isConnected;

  String? _currentUserId;
  String? get currentUserId => _currentUserId;

  // Stream controllers for real-time events
  final StreamController<bool> _connectionController =
      StreamController<bool>.broadcast();
  Stream<bool> get connectionStream => _connectionController.stream;

  final StreamController<ChatMessage> _messageController =
      StreamController<ChatMessage>.broadcast();
  Stream<ChatMessage> get messageStream => _messageController.stream;

  final StreamController<Map<String, dynamic>> _presenceController =
      StreamController<Map<String, dynamic>>.broadcast();
  Stream<Map<String, dynamic>> get presenceStream =>
      _presenceController.stream;

  final StreamController<Map<String, dynamic>> _typingController =
      StreamController<Map<String, dynamic>>.broadcast();
  Stream<Map<String, dynamic>> get typingStream => _typingController.stream;

  // Local message cache
  final Map<String, List<ChatMessage>> _messageCache = {};

  // Active chat rooms
  final Set<String> _joinedRooms = {};

  /// Initialize connection with user ID
  Future<void> connect(String userId) async {
    if (_isConnected) {
      debugPrint('[ChatSocket] Already connected');
      return;
    }

    _currentUserId = userId;
    debugPrint('[ChatSocket] Connecting for user: $userId');

    // Simulate connection (replace with actual Socket.IO connection)
    await Future.delayed(const Duration(milliseconds: 500));

    _isConnected = true;
    _connectionController.add(true);
    debugPrint('[ChatSocket] Connected successfully');

    // Start listening to events (simulate for now)
    _simulateIncomingMessages();
  }

  /// Join a chat room (community or direct)
  Future<void> joinRoom(String roomId, {ChatType? type}) async {
    if (!_isConnected) {
      debugPrint('[ChatSocket] Not connected. Cannot join room: $roomId');
      return;
    }

    if (_joinedRooms.contains(roomId)) {
      debugPrint('[ChatSocket] Already in room: $roomId');
      return;
    }

    debugPrint('[ChatSocket] Joining room: $roomId (type: ${type?.name})');

    // Emit join room event to backend via Socket.IO
    // In real implementation:
    // socket.emit('join_room', {'room_id': roomId, 'type': type?.name});

    _joinedRooms.add(roomId);

    // Load historical messages for this room
    await _loadRoomMessages(roomId);
  }

  /// Leave a chat room
  void leaveRoom(String roomId) {
    if (!_joinedRooms.contains(roomId)) return;

    debugPrint('[ChatSocket] Leaving room: $roomId');

    // Emit leave room event
    // socket.emit('leave_room', {'room_id': roomId});

    _joinedRooms.remove(roomId);
  }

  /// Send a message to a chat room
  Future<void> sendMessage({
    required String roomId,
    required String content,
    MessageType type = MessageType.text,
    String? replyToId,
    Map<String, dynamic>? metadata,
  }) async {
    if (!_isConnected || _currentUserId == null) {
      debugPrint('[ChatSocket] Cannot send message: Not connected');
      return;
    }

    final message = ChatMessage(
      id: 'msg-${DateTime.now().millisecondsSinceEpoch}',
      chatRoomId: roomId,
      senderId: _currentUserId!,
      senderName: 'You', // Replace with actual user name
      content: content,
      type: type,
      timestamp: DateTime.now(),
      isRead: false,
      replyToId: replyToId,
      metadata: metadata,
    );

    debugPrint('[ChatSocket] Sending message to room: $roomId');

    // Emit message to backend via Socket.IO
    // socket.emit('send_message', message.toJson());

    // Add to local cache immediately (optimistic update)
    _messageCache.putIfAbsent(roomId, () => []).add(message);

    // Broadcast to local listeners
    _messageController.add(message);
  }

  /// Send typing indicator
  void sendTypingIndicator(String roomId, bool isTyping) {
    if (!_isConnected) return;

    debugPrint('[ChatSocket] Typing indicator: $roomId = $isTyping');

    // Emit typing event
    // socket.emit('typing', {
    //   'room_id': roomId,
    //   'user_id': _currentUserId,
    //   'is_typing': isTyping,
    // });
  }

  /// Get messages for a room from cache
  List<ChatMessage> getMessages(String roomId) {
    return _messageCache[roomId] ?? [];
  }

  /// Load historical messages for a room
  Future<void> _loadRoomMessages(String roomId) async {
    debugPrint('[ChatSocket] Loading messages for room: $roomId');

    // In real implementation: fetch from backend API
    // For now, create mock messages
    final mockMessages = _generateMockMessages(roomId);

    _messageCache[roomId] = mockMessages;

    // Notify listeners
    for (final msg in mockMessages) {
      _messageController.add(msg);
    }
  }

  /// Simulate incoming messages (for demo/testing)
  void _simulateIncomingMessages() {
    // Simulate instructor message after 5 seconds
    Future.delayed(const Duration(seconds: 5), () {
      if (!_connectionController.isClosed && _isConnected) {
        final msg = ChatMessage(
          id: 'msg-instructor-${DateTime.now().millisecondsSinceEpoch}',
          chatRoomId: 'chat-ai-101', // AI Foundations course
          senderId: 'instructor-001',
          senderName: 'Dr. Sarah Johnson',
          senderAvatar: null,
          content:
              'Welcome to AI Foundations! Feel free to ask any questions.',
          type: MessageType.text,
          timestamp: DateTime.now(),
          isRead: false,
        );

        _messageCache.putIfAbsent('chat-ai-101', () => []).add(msg);
        _messageController.add(msg);
      }
    });

    // Simulate community message
    Future.delayed(const Duration(seconds: 10), () {
      if (!_connectionController.isClosed && _isConnected) {
        final msg = ChatMessage(
          id: 'msg-community-${DateTime.now().millisecondsSinceEpoch}',
          chatRoomId: 'chat-ds-masterclass',
          senderId: 'learner-042',
          senderName: 'John Doe',
          content: 'Can anyone help with the NumPy assignment?',
          type: MessageType.text,
          timestamp: DateTime.now(),
          isRead: false,
        );

        _messageCache.putIfAbsent('chat-ds-masterclass', () => []).add(msg);
        _messageController.add(msg);
      }
    });
  }

  /// Generate mock messages for demo
  List<ChatMessage> _generateMockMessages(String roomId) {
    final now = DateTime.now();
    return [
      ChatMessage(
        id: 'msg-1',
        chatRoomId: roomId,
        senderId: 'system',
        senderName: 'System',
        content: 'Welcome to the course community!',
        type: MessageType.system,
        timestamp: now.subtract(const Duration(days: 1)),
        isRead: true,
      ),
      ChatMessage(
        id: 'msg-2',
        chatRoomId: roomId,
        senderId: 'instructor-001',
        senderName: 'Dr. Sarah Johnson',
        content: 'Hello everyone! Looking forward to this journey together.',
        type: MessageType.text,
        timestamp: now.subtract(const Duration(hours: 12)),
        isRead: true,
      ),
    ];
  }

  /// Disconnect from socket
  void disconnect() {
    if (!_isConnected) return;

    debugPrint('[ChatSocket] Disconnecting');

    // Leave all rooms
    for (final roomId in _joinedRooms.toList()) {
      leaveRoom(roomId);
    }

    _isConnected = false;
    _currentUserId = null;
    _connectionController.add(false);
  }

  /// Clean up resources
  void dispose() {
    disconnect();
    _connectionController.close();
    _messageController.close();
    _presenceController.close();
    _typingController.close();
    _messageCache.clear();
    _joinedRooms.clear();
  }
}

/// Global instance
final chatSocketService = ChatSocketService();
