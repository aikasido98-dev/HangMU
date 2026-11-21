//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

// ignore: unused_import
import 'dart:convert';
import 'package:hangmu_api/src/deserialize.dart';
import 'package:dio/dio.dart';

import 'package:hangmu_api/src/model/error_envelope.dart';
import 'package:hangmu_api/src/model/me.dart';
import 'package:hangmu_api/src/model/member_page.dart';
import 'package:hangmu_api/src/model/nickname_availability200_response.dart';
import 'package:hangmu_api/src/model/profile.dart';
import 'package:hangmu_api/src/model/update_me_request.dart';

class ProfileApi {

  final Dio _dio;

  const ProfileApi(this._dio);

  /// Theo dõi (PROF-02, PROF-04)
  /// Tự nhiên idempotent: đã theo dõi thì vẫn 204, không đổi gì (HM-PROF-201). Hồ sơ ẩn với người gọi, hoặc cặp mà 22.5 không cho, trả 404 &#x60;NOT_FOUND&#x60; như hồ sơ (DEC-064 mục 2, 4). Đủ &#x60;prof.follow.max_following&#x60; thì 409 &#x60;PROF_FOLLOW_LIMIT&#x60; kèm &#x60;details.max&#x60;.
  ///
  /// Parameters:
  /// * [userId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> followUser({ 
    required String userId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/users/{user_id}/follow'.replaceAll('{' r'user_id' '}', userId.toString());
    final _options = Options(
      method: r'PUT',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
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

  /// Người theo dõi (PROF-04)
  /// Hồ sơ ẩn với người xem, hoặc mức &#x60;follow_lists&#x60; không cho người xem, trả 404 &#x60;NOT_FOUND&#x60;. Bỏ người có hồ sơ ẩn với người xem; riêng danh sách người theo dõi của chính mình vẫn có dòng của trẻ dưới 16 tuổi đang theo dõi mình (DEC-064 mục 3). Mới nhất trước. Mỗi trang đếm vào &#x60;sec.abuse.profile_views_per_hour&#x60;.
  ///
  /// Parameters:
  /// * [userId] 
  /// * [cursor] - Cursor mờ do server cấp, ký HMAC, gắn với người gọi và bộ lọc (HM-API-209)
  /// * [limit] - Mặc định api.page.default_limit; lớn hơn api.page.max_size thì bị cắt (HM-API-205)
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [MemberPage] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<MemberPage>> listFollowers({ 
    required String userId,
    String? cursor,
    int? limit,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/users/{user_id}/followers'.replaceAll('{' r'user_id' '}', userId.toString());
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
          },
        ],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _queryParameters = <String, dynamic>{
      if (cursor != null) r'cursor': cursor,
      if (limit != null) r'limit': limit,
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    MemberPage? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<MemberPage, MemberPage>(rawData, 'MemberPage', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<MemberPage>(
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

  /// Đang theo dõi (PROF-04)
  /// Như &#x60;listFollowers&#x60;, cho những người mà &#x60;user_id&#x60; đang theo dõi (DEC-064 mục 3).
  ///
  /// Parameters:
  /// * [userId] 
  /// * [cursor] - Cursor mờ do server cấp, ký HMAC, gắn với người gọi và bộ lọc (HM-API-209)
  /// * [limit] - Mặc định api.page.default_limit; lớn hơn api.page.max_size thì bị cắt (HM-API-205)
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [MemberPage] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<MemberPage>> listFollowing({ 
    required String userId,
    String? cursor,
    int? limit,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/users/{user_id}/following'.replaceAll('{' r'user_id' '}', userId.toString());
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
          },
        ],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _queryParameters = <String, dynamic>{
      if (cursor != null) r'cursor': cursor,
      if (limit != null) r'limit': limit,
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    MemberPage? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<MemberPage, MemberPage>(rawData, 'MemberPage', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<MemberPage>(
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

  /// Nickname còn dùng được không (chỉ có hoặc không, không nêu lý do)
  /// 
  ///
  /// Parameters:
  /// * [nickname] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [NicknameAvailability200Response] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<NicknameAvailability200Response>> nicknameAvailability({ 
    required String nickname,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/nicknames/availability';
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
          },
        ],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _queryParameters = <String, dynamic>{
      r'nickname': nickname,
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    NicknameAvailability200Response? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<NicknameAvailability200Response, NicknameAvailability200Response>(rawData, 'NicknameAvailability200Response', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<NicknameAvailability200Response>(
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

  /// Hồ sơ của tôi kèm mức hiển thị, bộ đếm và bước onboarding tiếp theo (PROF-01)
  /// Phiên chờ câu trả lời AUTH-13 (&#x60;pending.owner_check&#x60;) chỉ nhận &#x60;nickname&#x60;, &#x60;avatar_preset&#x60;, &#x60;next_step&#x60; và không có ETag, vì người giữ máy có thể không phải chủ tài khoản (ASM-399).
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Me] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Me>> readMe({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/me';
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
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

    Me? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Me, Me>(rawData, 'Me', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Me>(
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

  /// Hồ sơ người khác theo mức hiển thị (PROF-02)
  /// Trường tùy chọn chỉ có mặt khi người xem được thấy và trường có giá trị; trường bị ẩn và trường trống đều vắng mặt, để không lộ mức hiển thị hay nhóm tuổi (DEC-064 mục 3). Hồ sơ ẩn với người xem (tài khoản không hoạt động, đang chờ xóa, quan hệ chặn, người lớn xem trẻ dưới 16 tuổi…) trả 404 &#x60;NOT_FOUND&#x60;, không nói lý do (11 §11.3 mục 2, DEC-064 mục 2). Mỗi lần gọi đếm vào &#x60;ratelimit.read.per_minute&#x60; và &#x60;sec.abuse.profile_views_per_hour&#x60;.
  ///
  /// Parameters:
  /// * [userId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Profile] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Profile>> readProfile({ 
    required String userId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/users/{user_id}'.replaceAll('{' r'user_id' '}', userId.toString());
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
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

    Profile? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Profile, Profile>(rawData, 'Profile', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Profile>(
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

  /// Bỏ theo dõi
  /// Luôn 204, kể cả khi chưa theo dõi hay hồ sơ đã ẩn (HM-PROF-201, DEC-064 mục 4).
  ///
  /// Parameters:
  /// * [userId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> unfollowUser({ 
    required String userId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/users/{user_id}/follow'.replaceAll('{' r'user_id' '}', userId.toString());
    final _options = Options(
      method: r'DELETE',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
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

  /// Sửa hồ sơ và mức hiển thị (AUTH-03, PROF-03, PRIV-01)
  /// JSON Merge Patch: trường vắng giữ nguyên, &#x60;null&#x60; xóa trường tùy chọn (HM-API-202). Khi tài khoản còn &#x60;pending&#x60;, lần ghi đầu là bước AUTH-03: cần xong AUTH-08 và AUTH-09 (hoặc luồng phụ huynh), rồi tài khoản chuyển &#x60;active&#x60; trong cùng transaction; client gọi &#x60;POST /auth/refresh&#x60; để nhận scope &#x60;user&#x60;. Đổi nickname: lần đổi sau phải cách &#x60;prof.nickname.change_per_days&#x60; ngày, sớm hơn thì 429 &#x60;NICKNAME_CHANGE_TOO_SOON&#x60; kèm &#x60;Retry-After&#x60;; tên cũ được giữ cho chủ cũ (DEC-061, ASM-395). Chữ được chuẩn hóa (NFC, bỏ ký tự điều khiển và bidi), độ dài theo &#x60;prof.bio.max_chars&#x60;, &#x60;prof.favorite_text.max_chars&#x60;; &#x60;fan_since_year&#x60; từ &#x60;prof.fan_since.min_year&#x60; tới năm hiện tại (DEC-064 mục 6). Hồ sơ mới nhận mức hiển thị mặc định theo nhóm tuổi (DEC-064 mục 1).
  ///
  /// Parameters:
  /// * [ifMatch] - ETag đã đọc; thiếu → 428, lệch → 412 kèm current_version (HM-API-213)
  /// * [updateMeRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Me] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Me>> updateMe({ 
    required String ifMatch,
    required UpdateMeRequest updateMeRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/me';
    final _options = Options(
      method: r'PATCH',
      headers: <String, dynamic>{
        r'If-Match': ifMatch,
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[
          {
            'type': 'http',
            'scheme': 'bearer',
            'name': 'userBearer',
          },
        ],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = jsonEncode(updateMeRequest);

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

    Me? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Me, Me>(rawData, 'Me', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Me>(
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
