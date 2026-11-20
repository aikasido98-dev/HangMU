//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/field_visibility_patch.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'update_me_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class UpdateMeRequest {
  /// Returns a new [UpdateMeRequest] instance.
  UpdateMeRequest({

     this.nickname,

     this.avatarPreset,

     this.bio,

     this.favoritePlayerText,

     this.favoriteEraText,

     this.favoriteTopicsText,

     this.fanSinceYear,

     this.fieldVisibility,

     this.avatarMediaId,
  });

  @JsonKey(
    
    name: r'nickname',
    required: false,
    includeIfNull: false,
  )


  final String? nickname;



  @JsonKey(
    
    name: r'avatar_preset',
    required: false,
    includeIfNull: false,
  )


  final String? avatarPreset;



  @JsonKey(
    
    name: r'bio',
    required: false,
    includeIfNull: false,
  )


  final String? bio;



  @JsonKey(
    
    name: r'favorite_player_text',
    required: false,
    includeIfNull: false,
  )


  final String? favoritePlayerText;



  @JsonKey(
    
    name: r'favorite_era_text',
    required: false,
    includeIfNull: false,
  )


  final String? favoriteEraText;



  @JsonKey(
    
    name: r'favorite_topics_text',
    required: false,
    includeIfNull: false,
  )


  final String? favoriteTopicsText;



          // minimum: 1
          // maximum: 9999
  @JsonKey(
    
    name: r'fan_since_year',
    required: false,
    includeIfNull: false,
  )


  final int? fanSinceYear;



  @JsonKey(
    
    name: r'field_visibility',
    required: false,
    includeIfNull: false,
  )


  final FieldVisibilityPatch? fieldVisibility;



      /// Ảnh đã tải lên (HM-PROF-109). Dưới 16 tuổi: 403 `MINR_AGE_RESTRICTED`; flag `feature.comm.media_image.enabled` tắt: 403 `MEDIA_DISABLED`; ảnh không thuộc người gọi: 404 (DEC-064 mục 7)
  @JsonKey(
    
    name: r'avatar_media_id',
    required: false,
    includeIfNull: false,
  )


  final String? avatarMediaId;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is UpdateMeRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            nickname,
            avatarPreset,
            bio,
            favoritePlayerText,
            favoriteEraText,
            favoriteTopicsText,
            fanSinceYear,
            fieldVisibility,
            avatarMediaId,
        ],
        [
            other.nickname,
            other.avatarPreset,
            other.bio,
            other.favoritePlayerText,
            other.favoriteEraText,
            other.favoriteTopicsText,
            other.fanSinceYear,
            other.fieldVisibility,
            other.avatarMediaId,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        nickname,
        avatarPreset,
        bio,
        favoritePlayerText,
        favoriteEraText,
        favoriteTopicsText,
        fanSinceYear,
        fieldVisibility,
        avatarMediaId,
    ],);

  factory UpdateMeRequest.fromJson(Map<String, dynamic> json) => _$UpdateMeRequestFromJson(json);

  Map<String, dynamic> toJson() => _$UpdateMeRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

