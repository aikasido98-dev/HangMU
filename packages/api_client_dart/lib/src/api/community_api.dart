//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

// ignore: unused_import
import 'dart:convert';
import 'package:hangmu_api/src/deserialize.dart';
import 'package:dio/dio.dart';

import 'package:hangmu_api/src/model/comment.dart';
import 'package:hangmu_api/src/model/comment_page.dart';
import 'package:hangmu_api/src/model/create_comment_request.dart';
import 'package:hangmu_api/src/model/create_post_request.dart';
import 'package:hangmu_api/src/model/edit_comment_request.dart';
import 'package:hangmu_api/src/model/edit_post_request.dart';
import 'package:hangmu_api/src/model/error_envelope.dart';
import 'package:hangmu_api/src/model/like_target_request.dart';
import 'package:hangmu_api/src/model/list_mention_candidates200_response.dart';
import 'package:hangmu_api/src/model/member_page.dart';
import 'package:hangmu_api/src/model/post.dart';
import 'package:hangmu_api/src/model/post_page.dart';
import 'package:hangmu_api/src/model/reaction_state.dart';
import 'package:hangmu_api/src/model/reply_page.dart';

class CommunityApi {

  final Dio _dio;

  const CommunityApi(this._dio);

  /// Bình luận hoặc trả lời (COMM-03, COMM-04)
  /// Gửi lại cùng Idempotency-Key nhận đúng bình luận đầu tiên. Bài không hiện với người viết: 404; bài chưa đăng hoặc đã khóa bình luận: 409 &#x60;COMM_COMMENTS_CLOSED&#x60; (AC-COMM-24). &#x60;parent_comment_id&#x60; phải là bình luận của bài hiện đầy đủ với người viết, nếu không thì 404; trả lời một trả lời thì gắn vào bình luận cấp 1 và nhắc tác giả được trả lời (R3, DEC-065 mục 3). Chữ 1 tới &#x60;comm.comment.max_chars&#x60; ký tự; giới hạn &#x60;comm.comment.max_per_hour.*&#x60;.
  ///
  /// Parameters:
  /// * [postId] 
  /// * [idempotencyKey] - UUID client sinh một lần cho mỗi ý định, giữ qua mọi lần thử lại (P-F F.4)
  /// * [createCommentRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Comment] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Comment>> createComment({ 
    required String postId,
    required String idempotencyKey,
    required CreateCommentRequest createCommentRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/posts/{post_id}/comments'.replaceAll('{' r'post_id' '}', postId.toString());
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        r'Idempotency-Key': idempotencyKey,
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
      _bodyData = jsonEncode(createCommentRequest);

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

    Comment? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Comment, Comment>(rawData, 'Comment', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Comment>(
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

  /// Đăng bài chữ (COMM-02)
  /// Gửi lại cùng Idempotency-Key và cùng nội dung, tuần tự hay song song, đều nhận đúng bài đầu tiên kèm &#x60;Idempotent-Replayed: true&#x60; (AC-COMM-01, DEC-065 mục 13). Bài qua hook kiểm duyệt trước: bị giữ thì &#x60;status &#x3D; pending_moderation&#x60;; tác giả 13–15 tuổi luôn chờ duyệt (R40); bị chặn thì 422 &#x60;COMM_CONTENT_BLOCKED&#x60; kèm &#x60;details.reason_code&#x60;. Chữ chuẩn hóa (NFC, bỏ ký tự điều khiển và bidi), dài tới &#x60;comm.post.max_chars&#x60;. Mention vượt &#x60;comm.mention.max_per_item.*&#x60; là 422; mention không hợp lệ thành chữ thường, không báo lỗi (R7). Vượt &#x60;comm.post.max_per_day.*&#x60; trong ngày giờ Việt Nam: 429 kèm &#x60;Retry-After&#x60; (R4). Có &#x60;media_ids&#x60;: dưới 16 tuổi 403 &#x60;MINR_AGE_RESTRICTED&#x60;, còn lại 403 &#x60;FEATURE_DISABLED&#x60; vì CsamGate đóng tới slice 06 (DEC-065 mục 3).
  ///
  /// Parameters:
  /// * [idempotencyKey] - UUID client sinh một lần cho mỗi ý định, giữ qua mọi lần thử lại (P-F F.4)
  /// * [createPostRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Post] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Post>> createPost({ 
    required String idempotencyKey,
    required CreatePostRequest createPostRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/posts';
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        r'Idempotency-Key': idempotencyKey,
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
      _bodyData = jsonEncode(createPostRequest);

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

    Post? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Post, Post>(rawData, 'Post', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Post>(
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

  /// Xóa bình luận
  /// Tác giả xóa bình luận đang chờ duyệt, đã đăng hoặc bị ẩn, kể cả khi bài không còn hiện với họ; gọi lại vẫn 204. Bình luận bị gỡ hoặc bị từ chối được giữ: 409 (DEC-065 mục 8). Còn trả lời hiện thì người khác thấy tombstone (HM-COMM-105).
  ///
  /// Parameters:
  /// * [commentId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> deleteComment({ 
    required String commentId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/comments/{comment_id}'.replaceAll('{' r'comment_id' '}', commentId.toString());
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

  /// Xóa bài (COMM-03)
  /// Tác giả xóa bài đang chờ duyệt, đã đăng hoặc bị ẩn; gọi lại vẫn 204. Bài bị gỡ hoặc bị từ chối được giữ làm bằng chứng: 409 &#x60;STATE_TRANSITION_INVALID&#x60; (bảng 12.4, DEC-065 mục 8). Bài xóa rồi trả 404 với mọi người, kể cả tác giả; bình luận của bài không còn hiện (R6, HM-COMM-120). Người khác nhận 404.
  ///
  /// Parameters:
  /// * [postId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> deletePost({ 
    required String postId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/posts/{post_id}'.replaceAll('{' r'post_id' '}', postId.toString());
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

  /// Sửa bình luận
  /// Như &#x60;editPost&#x60; (DEC-065 mục 3, 8); sự kiện &#x60;comment.updated&#x60;.
  ///
  /// Parameters:
  /// * [commentId] 
  /// * [ifMatch] - ETag đã đọc; thiếu → 428, lệch → 412 kèm current_version (HM-API-213)
  /// * [editCommentRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Comment] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Comment>> editComment({ 
    required String commentId,
    required String ifMatch,
    required EditCommentRequest editCommentRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/comments/{comment_id}'.replaceAll('{' r'comment_id' '}', commentId.toString());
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
      _bodyData = jsonEncode(editCommentRequest);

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

    Comment? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Comment, Comment>(rawData, 'Comment', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Comment>(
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

  /// Sửa chữ của bài (COMM-02)
  /// Chỉ tác giả, trong &#x60;comm.edit.window_minutes&#x60; phút từ lúc tạo, ở &#x60;pending_moderation&#x60; hoặc &#x60;published&#x60;. Thứ tự lỗi: 404 (không phải tác giả hoặc đã xóa), 428, 412, 409 &#x60;COMM_EDIT_WINDOW_CLOSED&#x60;, 409 &#x60;STATE_TRANSITION_INVALID&#x60; (DEC-065 mục 3). Bản cũ vào lịch sử sửa; hook chạy lại: bị giữ thì bài về &#x60;pending_moderation&#x60;, bị chặn thì giữ bản cũ và trả 422; nhãn &#x60;adults_only&#x60; không bao giờ bị hạ (R12, R40, R41).
  ///
  /// Parameters:
  /// * [postId] 
  /// * [ifMatch] - ETag đã đọc; thiếu → 428, lệch → 412 kèm current_version (HM-API-213)
  /// * [editPostRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Post] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Post>> editPost({ 
    required String postId,
    required String ifMatch,
    required EditPostRequest editPostRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/posts/{post_id}'.replaceAll('{' r'post_id' '}', postId.toString());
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
      _bodyData = jsonEncode(editPostRequest);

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

    Post? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Post, Post>(rawData, 'Post', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Post>(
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

  /// Like (COMM-01, COMM-03)
  /// Gọi lại không đổi số đếm. Đích không hiện đầy đủ với người gọi: 404; nội dung chưa đăng của chính mình: 409 &#x60;STATE_TRANSITION_INVALID&#x60; (R8, DEC-065 mục 9).
  ///
  /// Parameters:
  /// * [targetType] 
  /// * [targetId] 
  /// * [likeTargetRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [ReactionState] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<ReactionState>> likeTarget({ 
    required String targetType,
    required String targetId,
    required LikeTargetRequest likeTargetRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/targets/{target_type}/{target_id}/reaction'.replaceAll('{' r'target_type' '}', targetType.toString()).replaceAll('{' r'target_id' '}', targetId.toString());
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
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = jsonEncode(likeTargetRequest);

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

    ReactionState? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<ReactionState, ReactionState>(rawData, 'ReactionState', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<ReactionState>(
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

  /// Bình luận cấp 1 của bài (COMM-03)
  /// Cũ nhất trước theo (&#x60;created_at&#x60;, &#x60;id&#x60;). Mỗi dòng là bình luận, placeholder &#x60;hidden_for_minor&#x60; hoặc tombstone (chỉ khi còn trả lời hiện); mọi bộ lọc nằm trong truy vấn trước khi cắt trang (DEC-065 mục 6). Bài không hiện với người xem trả 404.
  ///
  /// Parameters:
  /// * [postId] 
  /// * [cursor] - Cursor mờ do server cấp, ký HMAC, gắn với người gọi và bộ lọc (HM-API-209)
  /// * [limit] - Mặc định api.page.default_limit; lớn hơn api.page.max_size thì bị cắt (HM-API-205)
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [CommentPage] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<CommentPage>> listComments({ 
    required String postId,
    String? cursor,
    int? limit,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/posts/{post_id}/comments'.replaceAll('{' r'post_id' '}', postId.toString());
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

    CommentPage? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<CommentPage, CommentPage>(rawData, 'CommentPage', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<CommentPage>(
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

  /// Bảng tin \&quot;Mới nhất\&quot; hoặc \&quot;Theo dõi\&quot; (COMM-01, khối Home)
  /// Bài đã đăng hiện với người xem (R16, R42), mới nhất trước theo (&#x60;published_at&#x60;, &#x60;id&#x60;). \&quot;Theo dõi\&quot; gồm bài của người đang theo dõi và của chính người xem (AC-COMM-30). Cursor gắn người xem và bộ lọc; bài đăng sau khi tải trang 1 không chen vào các trang sau (AC-COMM-04). Trang đầu của \&quot;Mới nhất\&quot; đi qua cache &#x60;feed:latest:ids&#x60; (R19, DEC-065 mục 10).
  ///
  /// Parameters:
  /// * [filter] 
  /// * [cursor] - Cursor mờ do server cấp, ký HMAC, gắn với người gọi và bộ lọc (HM-API-209)
  /// * [limit] - Mặc định api.page.default_limit; lớn hơn api.page.max_size thì bị cắt (HM-API-205)
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [PostPage] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<PostPage>> listFeed({ 
    String? filter = 'latest',
    String? cursor,
    int? limit,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/feed';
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
      if (filter != null) r'filter': filter,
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

    PostPage? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<PostPage, PostPage>(rawData, 'PostPage', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<PostPage>(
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

  /// Người đã Like
  /// Mới nhất trước. Bỏ người có hồ sơ ẩn với người xem (DEC-064 mục 2): chặn, tài khoản đang chờ xóa hoặc bị khóa, và người dưới 16 tuổi khi người xem là người lớn. Số đếm toàn cục không đổi (R9, HM-COMM-121).
  ///
  /// Parameters:
  /// * [targetType] 
  /// * [targetId] 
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
  Future<Response<MemberPage>> listLikers({ 
    required String targetType,
    required String targetId,
    String? cursor,
    int? limit,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/targets/{target_type}/{target_id}/reactions'.replaceAll('{' r'target_type' '}', targetType.toString()).replaceAll('{' r'target_id' '}', targetId.toString());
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

  /// Bài của một người (PROF-01, PROF-02)
  /// Hồ sơ ẩn với người xem trả 404 (DEC-064 mục 2). Chủ hồ sơ thấy mọi trạng thái trừ &#x60;deleted&#x60;, theo (&#x60;created_at&#x60;, &#x60;id&#x60;) giảm; người khác thấy bài hiện với họ theo (&#x60;published_at&#x60;, &#x60;id&#x60;) giảm (DEC-065 mục 10, 16).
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
  /// Returns a [Future] containing a [Response] with a [PostPage] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<PostPage>> listMemberPosts({ 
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
    final _path = r'/users/{user_id}/posts'.replaceAll('{' r'user_id' '}', userId.toString());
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

    PostPage? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<PostPage, PostPage>(rawData, 'PostPage', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<PostPage>(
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

  /// Gợi ý khi gõ \&quot;@\&quot; (COMM-02, COMM-03)
  /// Nickname bắt đầu bằng &#x60;q&#x60; (đã chuẩn hóa), tối đa &#x60;api.page.default_limit&#x60; người thỏa R7, R43 theo người gọi. Danh sách không đổi theo bài, để không lộ tuổi hay quan hệ chặn của người khác; điều kiện theo bài chỉ áp khi lưu mention (DEC-065 mục 11). &#x60;post_id&#x60; không hiện với người gọi trả 422 như ID không tồn tại. Người dưới 13 tuổi, tài khoản đang xét tuổi hoặc chưa đồng ý điều khoản nhận 403 (R39, R46).
  ///
  /// Parameters:
  /// * [q] 
  /// * [postId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [ListMentionCandidates200Response] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<ListMentionCandidates200Response>> listMentionCandidates({ 
    required String q,
    String? postId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/users/mention-candidates';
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
      r'q': q,
      if (postId != null) r'post_id': postId,
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    ListMentionCandidates200Response? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<ListMentionCandidates200Response, ListMentionCandidates200Response>(rawData, 'ListMentionCandidates200Response', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<ListMentionCandidates200Response>(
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

  /// Luồng trả lời (COMM-04)
  /// 404 trừ khi bình luận cấp 1 hiện với người xem, kể cả dưới dạng tombstone hay placeholder; &#x60;parent&#x60; là bình luận đó ở đúng dạng ấy (DEC-065 mục 6).
  ///
  /// Parameters:
  /// * [commentId] 
  /// * [cursor] - Cursor mờ do server cấp, ký HMAC, gắn với người gọi và bộ lọc (HM-API-209)
  /// * [limit] - Mặc định api.page.default_limit; lớn hơn api.page.max_size thì bị cắt (HM-API-205)
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [ReplyPage] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<ReplyPage>> listReplies({ 
    required String commentId,
    String? cursor,
    int? limit,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/comments/{comment_id}/replies'.replaceAll('{' r'comment_id' '}', commentId.toString());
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

    ReplyPage? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<ReplyPage, ReplyPage>(rawData, 'ReplyPage', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<ReplyPage>(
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

  /// Chi tiết bài (COMM-03, link chia sẻ)
  /// 404 khi bài không hiện với người xem (R16, R42): chưa đăng, đã xóa, quan hệ chặn, tác giả bị ẩn, bài &#x60;adults_only&#x60; với người chưa phải người lớn. Tác giả thấy bài của mình ở mọi trạng thái trừ &#x60;deleted&#x60; (DEC-065 mục 5) và là người duy nhất nhận ETag.
  ///
  /// Parameters:
  /// * [postId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [Post] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<Post>> readPost({ 
    required String postId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/posts/{post_id}'.replaceAll('{' r'post_id' '}', postId.toString());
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

    Post? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<Post, Post>(rawData, 'Post', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<Post>(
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

  /// Bỏ Like
  /// Gỡ Like của chính mình khi còn và đích chưa xóa, kể cả khi đích không còn hiện với mình (DEC-065 mục 9).
  ///
  /// Parameters:
  /// * [targetType] 
  /// * [targetId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [ReactionState] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<ReactionState>> unlikeTarget({ 
    required String targetType,
    required String targetId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/targets/{target_type}/{target_id}/reaction'.replaceAll('{' r'target_type' '}', targetType.toString()).replaceAll('{' r'target_id' '}', targetId.toString());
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

    ReactionState? _responseData;

    try {
final rawData = _response.data;
_responseData = rawData == null ? null : deserialize<ReactionState, ReactionState>(rawData, 'ReactionState', growable: true);

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<ReactionState>(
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
