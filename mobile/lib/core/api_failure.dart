import 'package:dio/dio.dart';

/// The error envelope of spec 03 §3.2.4 as the screens read it.
class ApiFailure implements Exception {
  const ApiFailure(this.code, [this.details = const {}]);

  factory ApiFailure.of(Object error) {
    if (error is ApiFailure) {
      return error;
    }
    final body = error is DioException ? error.response?.data : null;
    if (body is Map && body['error'] is Map) {
      final envelope = body['error'] as Map;
      final details = envelope['details'];
      return ApiFailure(
        envelope['code'] as String? ?? 'UNKNOWN',
        details is Map ? Map<String, dynamic>.from(details) : const {},
      );
    }
    return const ApiFailure('NETWORK');
  }

  final String code;
  final Map<String, dynamic> details;

  int? get retryAfterSeconds => details['retry_after_seconds'] as int?;

  @override
  String toString() => 'ApiFailure($code)';
}

/// Runs an API call and turns whatever it throws into an [ApiFailure].
Future<T> apiCall<T>(Future<T> Function() request) async {
  try {
    return await request();
  } on Object catch (error) {
    throw ApiFailure.of(error);
  }
}
