import 'package:dio/dio.dart';

import 'token_store.dart';

/// Swaps a refresh token for a new pair; null when the server refused it.
typedef Refresh = Future<({String access, String refresh})?> Function(String refreshToken);

/// Bearer token on every call. A 401 `AUTH_TOKEN_EXPIRED` refreshes once for every call waiting
/// on it (QueuedInterceptor handles errors one at a time, so the refresh is single-flight,
/// ADR-008), then repeats the call once through [_retry], a client without this interceptor.
/// A revoked session or a refused refresh signs out.
class AuthInterceptor extends QueuedInterceptor {
  AuthInterceptor(this._tokens, this._refresh, this._retry, {required this.onSignedOut});

  static const _signedOut = {
    'AUTH_SESSION_REVOKED',
    'AUTH_REFRESH_INVALID',
    'AUTH_REFRESH_REUSED',
  };

  final TokenStore _tokens;
  final Refresh _refresh;
  final Dio _retry;
  final Future<void> Function() onSignedOut;

  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    final access = _tokens.access;
    if (access != null && !options.headers.containsKey('Authorization')) {
      options.headers['Authorization'] = 'Bearer $access';
    }
    handler.next(options);
  }

  @override
  Future<void> onError(DioException err, ErrorInterceptorHandler handler) async {
    final code = _codeOf(err.response);
    if (_signedOut.contains(code)) {
      await onSignedOut();
    }
    final options = err.requestOptions;
    if (code != 'AUTH_TOKEN_EXPIRED' || options.extra['retried'] == true) {
      return handler.next(err);
    }
    final sentWith = options.headers['Authorization'];
    if (sentWith == 'Bearer ${_tokens.access}' && !await _refreshed()) {
      await onSignedOut();
      return handler.next(err);
    }
    options
      ..headers['Authorization'] = 'Bearer ${_tokens.access}'
      ..extra['retried'] = true;
    try {
      handler.resolve(await _retry.fetch<dynamic>(options));
    } on DioException catch (again) {
      handler.next(again);
    }
  }

  Future<bool> _refreshed() async {
    final token = await _tokens.refreshToken();
    final pair = token == null ? null : await _refresh(token);
    if (pair == null) {
      return false;
    }
    await _tokens.save(access: pair.access, refresh: pair.refresh);
    return true;
  }

  static String? _codeOf(Response<dynamic>? response) {
    final body = response?.data;
    if (body is Map && body['error'] is Map) {
      return (body['error'] as Map)['code'] as String?;
    }
    return null;
  }
}
