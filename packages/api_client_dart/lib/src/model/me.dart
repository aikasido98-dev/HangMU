//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/field_visibility.dart';
import 'package:hangmu_api/src/model/profile_counts.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'me.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Me {
  /// Returns a new [Me] instance.
  Me({

    required  this.id,

    required  this.status,

    required  this.nickname,

    required  this.avatarPreset,

    required  this.version,

    required  this.nextStep,

     this.bio,

     this.favoritePlayerText,

     this.favoriteEraText,

     this.favoriteTopicsText,

     this.fanSinceYear,

     this.fieldVisibility,

     this.counts,

     this.nicknameChangeableAt,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final MeStatusEnum status;



  @JsonKey(
    
    name: r'nickname',
    required: true,
    includeIfNull: true,
  )


  final String? nickname;



  @JsonKey(
    
    name: r'avatar_preset',
    required: true,
    includeIfNull: true,
  )


  final String? avatarPreset;



          // minimum: 0
  @JsonKey(
    
    name: r'version',
    required: true,
    includeIfNull: false,
  )


  final int version;



  @JsonKey(
    
    name: r'next_step',
    required: true,
    includeIfNull: false,
  )


  final MeNextStepEnum nextStep;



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


  final FieldVisibility? fieldVisibility;



  @JsonKey(
    
    name: r'counts',
    required: false,
    includeIfNull: false,
  )


  final ProfileCounts? counts;



      /// Lần đổi nickname sớm nhất; `null` khi đổi được ngay (HM-PROF-107)
  @JsonKey(
    
    name: r'nickname_changeable_at',
    required: false,
    includeIfNull: false,
  )


  final DateTime? nicknameChangeableAt;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Me &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            status,
            nickname,
            avatarPreset,
            version,
            nextStep,
            bio,
            favoritePlayerText,
            favoriteEraText,
            favoriteTopicsText,
            fanSinceYear,
            fieldVisibility,
            counts,
            nicknameChangeableAt,
        ],
        [
            other.id,
            other.status,
            other.nickname,
            other.avatarPreset,
            other.version,
            other.nextStep,
            other.bio,
            other.favoritePlayerText,
            other.favoriteEraText,
            other.favoriteTopicsText,
            other.fanSinceYear,
            other.fieldVisibility,
            other.counts,
            other.nicknameChangeableAt,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        status,
        nickname,
        avatarPreset,
        version,
        nextStep,
        bio,
        favoritePlayerText,
        favoriteEraText,
        favoriteTopicsText,
        fanSinceYear,
        fieldVisibility,
        counts,
        nicknameChangeableAt,
    ],);

  factory Me.fromJson(Map<String, dynamic> json) => _$MeFromJson(json);

  Map<String, dynamic> toJson() => _$MeToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum MeStatusEnum {
@JsonValue(r'pending_verification')
pendingVerification(r'pending_verification'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'restricted')
restricted(r'restricted'),
@JsonValue(r'suspended')
suspended(r'suspended');

const MeStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


enum MeNextStepEnum {
@JsonValue(r'dob')
dob(r'dob'),
@JsonValue(r'guardian')
guardian(r'guardian'),
@JsonValue(r'consents')
consents(r'consents'),
@JsonValue(r'nickname')
nickname(r'nickname'),
@JsonValue(r'confirm_owner')
confirmOwner(r'confirm_owner'),
@JsonValue(r'none')
none(r'none');

const MeNextStepEnum(this.value);

final String value;

@override
String toString() => value;
}


