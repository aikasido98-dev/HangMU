import 'package:hangmu_api/src/model/account.dart';
import 'package:hangmu_api/src/model/author.dart';
import 'package:hangmu_api/src/model/change_my_consent_request.dart';
import 'package:hangmu_api/src/model/client_config.dart';
import 'package:hangmu_api/src/model/comment.dart';
import 'package:hangmu_api/src/model/comment_page.dart';
import 'package:hangmu_api/src/model/confirm_owner200_response.dart';
import 'package:hangmu_api/src/model/confirm_owner_request.dart';
import 'package:hangmu_api/src/model/create_comment_request.dart';
import 'package:hangmu_api/src/model/create_post_request.dart';
import 'package:hangmu_api/src/model/current_legal_documents200_response.dart';
import 'package:hangmu_api/src/model/current_legal_documents200_response_data_inner.dart';
import 'package:hangmu_api/src/model/cursor_page.dart';
import 'package:hangmu_api/src/model/edit_comment_request.dart';
import 'package:hangmu_api/src/model/edit_post_request.dart';
import 'package:hangmu_api/src/model/error.dart';
import 'package:hangmu_api/src/model/error_details.dart';
import 'package:hangmu_api/src/model/error_envelope.dart';
import 'package:hangmu_api/src/model/field_error.dart';
import 'package:hangmu_api/src/model/field_visibility.dart';
import 'package:hangmu_api/src/model/field_visibility_patch.dart';
import 'package:hangmu_api/src/model/like_target_request.dart';
import 'package:hangmu_api/src/model/list_mention_candidates200_response.dart';
import 'package:hangmu_api/src/model/logged_in.dart';
import 'package:hangmu_api/src/model/logged_in_user.dart';
import 'package:hangmu_api/src/model/me.dart';
import 'package:hangmu_api/src/model/member_page.dart';
import 'package:hangmu_api/src/model/member_summary.dart';
import 'package:hangmu_api/src/model/my_consents200_response.dart';
import 'package:hangmu_api/src/model/my_consents200_response_data_inner.dart';
import 'package:hangmu_api/src/model/my_counts.dart';
import 'package:hangmu_api/src/model/nickname_availability200_response.dart';
import 'package:hangmu_api/src/model/otp_challenge.dart';
import 'package:hangmu_api/src/model/otp_resend.dart';
import 'package:hangmu_api/src/model/otp_start.dart';
import 'package:hangmu_api/src/model/otp_verify.dart';
import 'package:hangmu_api/src/model/otp_verify_device.dart';
import 'package:hangmu_api/src/model/phone_change_pair.dart';
import 'package:hangmu_api/src/model/post.dart';
import 'package:hangmu_api/src/model/post_page.dart';
import 'package:hangmu_api/src/model/profile.dart';
import 'package:hangmu_api/src/model/profile_counts.dart';
import 'package:hangmu_api/src/model/reaction_state.dart';
import 'package:hangmu_api/src/model/refresh_request.dart';
import 'package:hangmu_api/src/model/relationship.dart';
import 'package:hangmu_api/src/model/reply_page.dart';
import 'package:hangmu_api/src/model/security_key_assertion.dart';
import 'package:hangmu_api/src/model/security_key_challenge.dart';
import 'package:hangmu_api/src/model/session_list.dart';
import 'package:hangmu_api/src/model/session_list_data_inner.dart';
import 'package:hangmu_api/src/model/set_my_identity200_response.dart';
import 'package:hangmu_api/src/model/set_my_identity_request.dart';
import 'package:hangmu_api/src/model/staff_activated.dart';
import 'package:hangmu_api/src/model/staff_activation.dart';
import 'package:hangmu_api/src/model/staff_activation_start.dart';
import 'package:hangmu_api/src/model/staff_identity.dart';
import 'package:hangmu_api/src/model/staff_me.dart';
import 'package:hangmu_api/src/model/staff_signed_in.dart';
import 'package:hangmu_api/src/model/start_phone_change200_response.dart';
import 'package:hangmu_api/src/model/start_phone_change_request.dart';
import 'package:hangmu_api/src/model/step_up_done.dart';
import 'package:hangmu_api/src/model/token_pair.dart';
import 'package:hangmu_api/src/model/update_me_request.dart';
import 'package:hangmu_api/src/model/verify_phone_change_request.dart';
import 'package:hangmu_api/src/model/verify_phone_change_request_codes.dart';
import 'package:hangmu_api/src/model/version_policy.dart';

final _regList = RegExp(r'^List<(.*)>$');
final _regSet = RegExp(r'^Set<(.*)>$');
final _regMap = RegExp(r'^Map<String,(.*)>$');

  ReturnType deserialize<ReturnType, BaseType>(dynamic value, String targetType, {bool growable= true}) {
      switch (targetType) {
        case 'String':
          return '$value' as ReturnType;
        case 'int':
          return (value is int ? value : int.parse('$value')) as ReturnType;
        case 'bool':
          if (value is bool) {
            return value as ReturnType;
          }
          final valueString = '$value'.toLowerCase();
          return (valueString == 'true' || valueString == '1') as ReturnType;
        case 'double':
          return (value is double ? value : double.parse('$value')) as ReturnType;
        case 'Account':
          return Account.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AudienceRestriction':
          
          
        case 'Author':
          return Author.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ChangeMyConsentRequest':
          return ChangeMyConsentRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ClientConfig':
          return ClientConfig.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Comment':
          return Comment.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CommentPage':
          return CommentPage.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ConfirmOwner200Response':
          return ConfirmOwner200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ConfirmOwnerRequest':
          return ConfirmOwnerRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ContentStatus':
          
          
        case 'CreateCommentRequest':
          return CreateCommentRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CreatePostRequest':
          return CreatePostRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CurrentLegalDocuments200Response':
          return CurrentLegalDocuments200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CurrentLegalDocuments200ResponseDataInner':
          return CurrentLegalDocuments200ResponseDataInner.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CursorPage':
          return CursorPage.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'EditCommentRequest':
          return EditCommentRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'EditPostRequest':
          return EditPostRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Error':
          return Error.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ErrorCode':
          
          
        case 'ErrorDetails':
          return ErrorDetails.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ErrorEnvelope':
          return ErrorEnvelope.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'FieldError':
          return FieldError.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'FieldVisibility':
          return FieldVisibility.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'FieldVisibilityPatch':
          return FieldVisibilityPatch.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'LikeTargetRequest':
          return LikeTargetRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'LimitClass':
          
          
        case 'ListMentionCandidates200Response':
          return ListMentionCandidates200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'LoggedIn':
          return LoggedIn.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'LoggedInUser':
          return LoggedInUser.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Me':
          return Me.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'MemberPage':
          return MemberPage.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'MemberSummary':
          return MemberSummary.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'MyConsents200Response':
          return MyConsents200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'MyConsents200ResponseDataInner':
          return MyConsents200ResponseDataInner.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'MyCounts':
          return MyCounts.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'NicknameAvailability200Response':
          return NicknameAvailability200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OtpChallenge':
          return OtpChallenge.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OtpResend':
          return OtpResend.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OtpStart':
          return OtpStart.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OtpVerify':
          return OtpVerify.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OtpVerifyDevice':
          return OtpVerifyDevice.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'PhoneChangePair':
          return PhoneChangePair.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Post':
          return Post.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'PostPage':
          return PostPage.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Profile':
          return Profile.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProfileCounts':
          return ProfileCounts.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ReactionState':
          return ReactionState.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'RefreshRequest':
          return RefreshRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Relationship':
          return Relationship.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ReplyPage':
          return ReplyPage.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SecurityKeyAssertion':
          return SecurityKeyAssertion.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SecurityKeyChallenge':
          return SecurityKeyChallenge.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SessionList':
          return SessionList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SessionListDataInner':
          return SessionListDataInner.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SetMyIdentity200Response':
          return SetMyIdentity200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SetMyIdentityRequest':
          return SetMyIdentityRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StaffActivated':
          return StaffActivated.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StaffActivation':
          return StaffActivation.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StaffActivationStart':
          return StaffActivationStart.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StaffIdentity':
          return StaffIdentity.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StaffMe':
          return StaffMe.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StaffRole':
          
          
        case 'StaffSignedIn':
          return StaffSignedIn.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StartPhoneChange200Response':
          return StartPhoneChange200Response.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StartPhoneChangeRequest':
          return StartPhoneChangeRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StepUpDone':
          return StepUpDone.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'TokenPair':
          return TokenPair.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'UpdateMeRequest':
          return UpdateMeRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'VerifyPhoneChangeRequest':
          return VerifyPhoneChangeRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'VerifyPhoneChangeRequestCodes':
          return VerifyPhoneChangeRequestCodes.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'VersionPolicy':
          return VersionPolicy.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Visibility':
          
          
        default:
          RegExpMatch? match;

          if (value is List && (match = _regList.firstMatch(targetType)) != null) {
            targetType = match![1]!; // ignore: parameter_assignments
            return value
              .map<BaseType>((dynamic v) => deserialize<BaseType, BaseType>(v, targetType, growable: growable))
              .toList(growable: growable) as ReturnType;
          }
          if (value is Set && (match = _regSet.firstMatch(targetType)) != null) {
            targetType = match![1]!; // ignore: parameter_assignments
            return value
              .map<BaseType>((dynamic v) => deserialize<BaseType, BaseType>(v, targetType, growable: growable))
              .toSet() as ReturnType;
          }
          if (value is Map && (match = _regMap.firstMatch(targetType)) != null) {
            targetType = match![1]!.trim(); // ignore: parameter_assignments
            return Map<String, BaseType>.fromIterables(
              value.keys as Iterable<String>,
              value.values.map((dynamic v) => deserialize<BaseType, BaseType>(v, targetType, growable: growable)),
            ) as ReturnType;
          }
          break;
    }
    throw Exception('Cannot deserialize');
  }