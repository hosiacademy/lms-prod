/// Instructor Profile model - represents facilitator/instructor data from backend
class InstructorProfile {
  final int id;
  final String facilitatorId;
  final String name;
  final String email;
  final String? department;
  final String? specialization;
  final String? facilitatorType;
  final bool isAvailable;

  // Performance metrics
  final double overallRating;
  final String? performanceBand;
  final int totalCoursesTaught;
  final double averageStudentRating;
  final double completionRate;

  // Availability
  final int maxCourses;
  final int currentCourseCount;
  final double utilizationRate;

  InstructorProfile({
    required this.id,
    required this.facilitatorId,
    required this.name,
    required this.email,
    this.department,
    this.specialization,
    this.facilitatorType,
    required this.isAvailable,
    this.overallRating = 0.0,
    this.performanceBand,
    this.totalCoursesTaught = 0,
    this.averageStudentRating = 0.0,
    this.completionRate = 0.0,
    this.maxCourses = 0,
    this.currentCourseCount = 0,
    this.utilizationRate = 0.0,
  });

  factory InstructorProfile.fromJson(Map<String, dynamic> json) {
    return InstructorProfile(
      id: json['id'] ?? 0,
      facilitatorId: json['facilitator_id'] ?? '',
      name: json['name'] ?? '',
      email: json['email'] ?? '',
      department: json['department'],
      specialization: json['specialization'],
      facilitatorType: json['facilitator_type'],
      isAvailable: json['is_available'] ?? false,
      overallRating: _parseDouble(json['overall_rating']),
      performanceBand: json['performance_band'],
      totalCoursesTaught: json['total_courses_taught'] ?? 0,
      averageStudentRating: _parseDouble(json['average_student_rating']),
      completionRate: _parseDouble(json['completion_rate']),
      maxCourses: json['max_courses'] ?? 0,
      currentCourseCount: json['current_course_count'] ?? 0,
      utilizationRate: _parseDouble(json['utilization_rate']),
    );
  }

  static double _parseDouble(dynamic value) {
    if (value == null) return 0.0;
    if (value is double) return value;
    if (value is int) return value.toDouble();
    if (value is String) return double.tryParse(value) ?? 0.0;
    return 0.0;
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'facilitator_id': facilitatorId,
      'name': name,
      'email': email,
      'department': department,
      'specialization': specialization,
      'facilitator_type': facilitatorType,
      'is_available': isAvailable,
      'overall_rating': overallRating,
      'performance_band': performanceBand,
      'total_courses_taught': totalCoursesTaught,
      'average_student_rating': averageStudentRating,
      'completion_rate': completionRate,
      'max_courses': maxCourses,
      'current_course_count': currentCourseCount,
      'utilization_rate': utilizationRate,
    };
  }
}

/// Instructor Course - represents a course assigned to an instructor
class InstructorCourse {
  final int id;
  final String title;
  final String status;
  final DateTime? startDate;
  final int enrolledCount;
  final String? type;

  InstructorCourse({
    required this.id,
    required this.title,
    required this.status,
    this.startDate,
    this.enrolledCount = 0,
    this.type,
  });

  factory InstructorCourse.fromJson(Map<String, dynamic> json) {
    return InstructorCourse(
      id: json['id'] ?? 0,
      title: json['title'] ?? '',
      status: json['status'] ?? 'assigned',
      startDate: json['start_date'] != null 
          ? DateTime.tryParse(json['start_date']) 
          : null,
      enrolledCount: json['enrolled_count'] ?? 0,
      type: json['type'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'status': status,
      'start_date': startDate?.toIso8601String(),
      'enrolled_count': enrolledCount,
      'type': type,
    };
  }
}

/// Instructor Student - represents a student in instructor's courses
class InstructorStudent {
  final int id;
  final String name;
  final String email;
  final String? chatRoomId;  // Changed from int to String? to match backend
  final int unreadCount;
  final String? lastMessage;
  final DateTime? lastMessageAt;
  final bool lastMessageFromMe;

  InstructorStudent({
    required this.id,
    required this.name,
    required this.email,
    this.chatRoomId,  // Now nullable String
    this.unreadCount = 0,
    this.lastMessage,
    this.lastMessageAt,
    this.lastMessageFromMe = false,
  });

  factory InstructorStudent.fromJson(Map<String, dynamic> json) {
    return InstructorStudent(
      id: json['id'] ?? 0,
      name: json['name'] ?? '',
      email: json['email'] ?? '',
      chatRoomId: json['chat_room_id'] as String?,  // Keep as String from backend
      unreadCount: json['unread_count'] ?? 0,
      lastMessage: json['last_message'],
      lastMessageAt: json['last_message_at'] != null
          ? DateTime.tryParse(json['last_message_at'])
          : null,
      lastMessageFromMe: json['last_message_from_me'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'email': email,
      'chat_room_id': chatRoomId,
      'unread_count': unreadCount,
      'last_message': lastMessage,
      'last_message_at': lastMessageAt?.toIso8601String(),
      'last_message_from_me': lastMessageFromMe,
    };
  }
}

/// Instructor Session - represents a BBB live session
class InstructorSession {
  final int id;
  final String title;
  final String status;
  final DateTime? scheduledAt;
  final String? joinUrl;

  InstructorSession({
    required this.id,
    required this.title,
    required this.status,
    this.scheduledAt,
    this.joinUrl,
  });

  factory InstructorSession.fromJson(Map<String, dynamic> json) {
    return InstructorSession(
      id: json['id'] ?? 0,
      title: json['title'] ?? '',
      status: json['status'] ?? 'scheduled',
      scheduledAt: json['scheduled_at'] != null
          ? DateTime.tryParse(json['scheduled_at'])
          : null,
      joinUrl: json['join_url'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'status': status,
      'scheduled_at': scheduledAt?.toIso8601String(),
      'join_url': joinUrl,
    };
  }
}

/// Instructor Dashboard Data - complete dashboard response from backend
class InstructorDashboardData {
  final InstructorProfile profile;
  final InstructorStats stats;
  final List<InstructorCourse> courses;
  final List<InstructorStudent> students;
  final List<InstructorSession> sessions;

  InstructorDashboardData({
    required this.profile,
    required this.stats,
    required this.courses,
    required this.students,
    required this.sessions,
  });

  factory InstructorDashboardData.fromJson(Map<String, dynamic> json) {
    final profileJson = json['profile'] as Map<String, dynamic>? ?? {};
    final statsJson = json['stats'] as Map<String, dynamic>? ?? {};
    final coursesJson = json['courses'] as List<dynamic>? ?? [];
    final studentsJson = json['students'] as List<dynamic>? ?? [];
    final sessionsJson = json['sessions'] as List<dynamic>? ?? [];

    return InstructorDashboardData(
      profile: InstructorProfile.fromJson(profileJson),
      stats: InstructorStats.fromJson(statsJson),
      courses: coursesJson
          .map((e) => InstructorCourse.fromJson(e as Map<String, dynamic>))
          .toList(),
      students: studentsJson
          .map((e) => InstructorStudent.fromJson(e as Map<String, dynamic>))
          .toList(),
      sessions: sessionsJson
          .map((e) => InstructorSession.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'profile': profile.toJson(),
      'stats': stats.toJson(),
      'courses': courses.map((c) => c.toJson()).toList(),
      'students': students.map((s) => s.toJson()).toList(),
      'sessions': sessions.map((s) => s.toJson()).toList(),
    };
  }
}

/// Instructor Stats - statistics for the instructor dashboard
class InstructorStats {
  final int coursesCount;
  final int studentsCount;
  final int unreadMessages;
  final int sessionsCount;

  InstructorStats({
    required this.coursesCount,
    required this.studentsCount,
    required this.unreadMessages,
    required this.sessionsCount,
  });

  factory InstructorStats.fromJson(Map<String, dynamic> json) {
    return InstructorStats(
      coursesCount: json['courses_count'] ?? 0,
      studentsCount: json['students_count'] ?? 0,
      unreadMessages: json['unread_messages'] ?? 0,
      sessionsCount: json['sessions_count'] ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'courses_count': coursesCount,
      'students_count': studentsCount,
      'unread_messages': unreadMessages,
      'sessions_count': sessionsCount,
    };
  }
}
