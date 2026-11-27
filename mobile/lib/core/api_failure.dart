import 'package:dio/dio.dart';

/// The error envelope of spec 03 §3.2.4 as the screens read it, with the HTTP status.
class ApiFailure implements Exception {
  const ApiFailure(this.code, [this.details = const {}, this.status, this.requestId]);

  factory ApiFailure.of(Object error) {
    if (error is ApiFailure) {
      return error;
    }
    final response = error is DioException ? error.response : null;
    final body = response?.data;
    if (body is Map && body['error'] is Map) {
      final envelope = body['error'] as Map;
      final details = envelope['details'];
      return ApiFailure(
        envelope['code'] as String? ?? 'UNKNOWN',
        details is Map ? Map<String, dynamic>.from(details) : const {},
        response?.statusCode,
        envelope['request_id'] as String?,
      );
    }
    return const ApiFailure('NETWORK');
  }

  final String code;
  final Map<String, dynamic> details;
  final int? status;

  /// The support code a member may copy for the support team, never the error code (P-E E.7).
  final String? requestId;

  /// The server stored this answer for its Idempotency-Key: 400, 404 and 422 come from the request
  /// itself and are replayed as they are (P-F F.2 "Lưu kết quả"). Anything else may be retried.
  bool get stored => status == 400 || status == 404 || status == 422;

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
