//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

// ignore: unused_import
import 'dart:convert';
import 'package:hangmu_api/src/deserialize.dart';
import 'package:dio/dio.dart';

import 'package:hangmu_api/src/model/error_envelope.dart';
import 'package:hangmu_api/src/model/security_key_assertion.dart';
import 'package:hangmu_api/src/model/security_key_challenge.dart';
import 'package:hangmu_api/src/model/staff_activated.dart';
import 'package:hangmu_api/src/model/staff_activation.dart';
import 'package:hangmu_api/src/model/staff_activation_start.dart';
import 'package:hangmu_api/src/model/staff_me.dart';
import 'package:hangmu_api/src/model/staff_signed_in.dart';
import 'package:hangmu_api/src/model/step_up_done.dart';

class AdminApi {

  final Dio _dio;

  const AdminApi(this._dio);

  /// Kích hoạt nhân sự bằng link, mã và khóa bảo mật (ADM-01)
  /// Link một lần, mã 8 ký tự do người mời đọc trực tiếp, hạn &#x60;adm.invite.ttl_hours&#x60;; sai mã 5 lần thì lời mời bị hủy và nhân sự chuyển &#x60;expired&#x60; (S9, 19.4). Khóa đồng bộ giữa các thiết bị (passkey) hay dữ liệu khóa hỏng: 401 &#x60;ADM_WEBAUTHN_FAILED&#x60;, lời mời vẫn dùng được (S2). Có thể khai tài khoản app của chính mình (HM-ADM-513). Không có đường mật khẩu, SMS hay TOTP (AC-ADM-03). Lời mời chỉ dùng một lần: gửi lại sau khi thành công nhận 422 như lời mời đã dùng, BFF đưa người dùng sang đăng nhập (idempotent tự nhiên, DEC-067 mục 14).
  ///
  /// Parameters:
  /// * [staffActivation] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [StaffActivated] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<StaffActivated>> activateStaff({ 
    required StaffActivation staffActivation,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/staff/activations';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = jsonEncode(staffActivation);

    } catch(error, stackTrace) {
      throw DioException(
         requestOptions: _options.compose(
          _dio.options,
          _path,
        ),
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    final _response = await _dio.request<Object>(
      _path,
      data: _bodyData,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    StaffActivated? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<StaffActivated, StaffActivated>(rawData, 'StaffActivated', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<StaffActivated>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Nhân sự đang đăng nhập, vai trò và quyền (ADM-01)
  /// Chỉ BFF gọi được: thiếu khóa BFF hoặc IP ngoài &#x60;adm.network.allowlist&#x60; thì 404 như ingress (19 S3). Token app nhận 401 &#x60;AUTH_REQUIRED&#x60; (S1). Phiên rảnh quá &#x60;adm.session.idle_timeout_minutes&#x60; hoặc quá &#x60;adm.session.max_hours&#x60; nhận 401 &#x60;ADM_SESSION_EXPIRED&#x60; (S5). &#x60;permissions&#x60; để web ẩn nút thiếu quyền; server vẫn kiểm mọi request (HM-ADM-514).
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [StaffMe] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<StaffMe>> readStaffMe({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/me';
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'apiKey',
            'name': 'staffSession',
            'keyName': 'Authorization',
            'where': 'header',
          },
        ],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    StaffMe? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<StaffMe, StaffMe>(rawData, 'StaffMe', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<StaffMe>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Lời nhắc đăng ký khóa bảo mật khi kích hoạt (ADM-01)
  /// Lời mời còn hạn thì trả PublicKeyCredentialCreationOptions: khóa FIDO2 rời (&#x60;cross-platform&#x60;), lưu trên khóa (&#x60;residentKey &#x3D; required&#x60;), xác minh người dùng (S2). Lời mời hết hạn, đã dùng hay đã hủy: 422 &#x60;ADM_INVITE_INVALID&#x60;.
  ///
  /// Parameters:
  /// * [staffActivationStart] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [SecurityKeyChallenge] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<SecurityKeyChallenge>> staffActivationOptions({ 
    required StaffActivationStart staffActivationStart,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/staff/activations/options';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = jsonEncode(staffActivationStart);

    } catch(error, stackTrace) {
      throw DioException(
         requestOptions: _options.compose(
          _dio.options,
          _path,
        ),
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    final _response = await _dio.request<Object>(
      _path,
      data: _bodyData,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    SecurityKeyChallenge? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<SecurityKeyChallenge, SecurityKeyChallenge>(rawData, 'SecurityKeyChallenge', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<SecurityKeyChallenge>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Kết thúc phiên nhân sự này (ADM-01)
  /// Thu hồi phiên, ghi audit &#x60;staff.logout&#x60;. Lần gọi sau với cùng phiên nhận 401 &#x60;ADM_SESSION_EXPIRED&#x60; như mọi phiên đã kết thúc (19.6: idempotent tự nhiên).
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> staffLogout({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/auth/logout';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'apiKey',
            'name': 'staffSession',
            'keyName': 'Authorization',
            'where': 'header',
          },
        ],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    return _response;
  }

  /// Đăng nhập bằng khóa bảo mật (ADM-01)
  /// Khóa đúng thì mở phiên; &#x60;session_token&#x60; chỉ BFF giữ, trong cookie &#x60;__Host-hm_adm&#x60; (19 S4, DEC-067 mục 3). Sai thì 401 &#x60;ADM_WEBAUTHN_FAILED&#x60;; sai &#x60;adm.login.max_failures&#x60; lần trong 15 phút với cùng khóa và địa chỉ thì 429 &#x60;RATE_LIMITED&#x60; trong &#x60;adm.login.lock_minutes&#x60; (S7). Không có đường mật khẩu, SMS hay TOTP (AC-ADM-03).
  ///
  /// Parameters:
  /// * [securityKeyAssertion] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [StaffSignedIn] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<StaffSignedIn>> staffSignIn({ 
    required SecurityKeyAssertion securityKeyAssertion,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/auth/webauthn/verify';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = jsonEncode(securityKeyAssertion);

    } catch(error, stackTrace) {
      throw DioException(
         requestOptions: _options.compose(
          _dio.options,
          _path,
        ),
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    final _response = await _dio.request<Object>(
      _path,
      data: _bodyData,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    StaffSignedIn? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<StaffSignedIn, StaffSignedIn>(rawData, 'StaffSignedIn', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<StaffSignedIn>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Challenge đăng nhập bằng khóa bảo mật (ADM-01)
  /// Chỉ BFF gọi, trong allowlist (19 S3). Challenge dùng một lần, hết hạn sau vài phút; khóa phải xác minh người dùng (S2).
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [SecurityKeyChallenge] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<SecurityKeyChallenge>> staffSignInOptions({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/auth/webauthn/options';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    SecurityKeyChallenge? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<SecurityKeyChallenge, SecurityKeyChallenge>(rawData, 'SecurityKeyChallenge', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<SecurityKeyChallenge>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Xác thực lại bằng khóa bảo mật (S6)
  /// Đặt lại thời điểm xác thực của phiên; client gửi lại thao tác bị 401 &#x60;ADM_STEP_UP_REQUIRED&#x60; với cùng &#x60;Idempotency-Key&#x60; (AC-ADM-13).
  ///
  /// Parameters:
  /// * [securityKeyAssertion] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [StepUpDone] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<StepUpDone>> staffStepUp({ 
    required SecurityKeyAssertion securityKeyAssertion,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/auth/step-up/verify';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'apiKey',
            'name': 'staffSession',
            'keyName': 'Authorization',
            'where': 'header',
          },
        ],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = jsonEncode(securityKeyAssertion);

    } catch(error, stackTrace) {
      throw DioException(
         requestOptions: _options.compose(
          _dio.options,
          _path,
        ),
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    final _response = await _dio.request<Object>(
      _path,
      data: _bodyData,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    StepUpDone? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<StepUpDone, StepUpDone>(rawData, 'StepUpDone', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<StepUpDone>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Challenge xác thực lại trước thao tác nhạy cảm (S6)
  /// Chỉ nhận khóa của chính nhân sự đang đăng nhập.
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [SecurityKeyChallenge] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<SecurityKeyChallenge>> staffStepUpOptions({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/admin/auth/step-up/options';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'apiKey',
            'name': 'staffSession',
            'keyName': 'Authorization',
            'where': 'header',
          },
        ],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    SecurityKeyChallenge? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<SecurityKeyChallenge, SecurityKeyChallenge>(rawData, 'SecurityKeyChallenge', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<SecurityKeyChallenge>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

}
