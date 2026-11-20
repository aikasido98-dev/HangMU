//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/profile_counts.dart';
import 'package:hangmu_api/src/model/relationship.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'profile.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Profile {
  /// Returns a new [Profile] instance.
  Profile({

    required  this.id,

    required  this.nickname,

    required  this.avatarPreset,

     this.bio,

     this.favoritePlayerText,

     this.favoriteEraText,

     this.favoriteTopicsText,

     this.fanSinceYear,

    required  this.followListsVisible,

    required  this.counts,

    required  this.relationship,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'nickname',
    required: true,
    includeIfNull: false,
  )


  final String nickname;



  @JsonKey(
    
    name: r'avatar_preset',
    required: true,
    includeIfNull: false,
  )


  final String avatarPreset;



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



      /// Người xem mở được danh sách người theo dõi và đang theo dõi
  @JsonKey(
    
    name: r'follow_lists_visible',
    required: true,
    includeIfNull: false,
  )


  final bool followListsVisible;



  @JsonKey(
    
    name: r'counts',
    required: true,
    includeIfNull: false,
  )


  final ProfileCounts counts;



  @JsonKey(
    
    name: r'relationship',
    required: true,
    includeIfNull: false,
  )


  final Relationship relationship;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Profile &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            nickname,
            avatarPreset,
            bio,
            favoritePlayerText,
            favoriteEraText,
            favoriteTopicsText,
            fanSinceYear,
            followListsVisible,
            counts,
            relationship,
        ],
        [
            other.id,
            other.nickname,
            other.avatarPreset,
            other.bio,
            other.favoritePlayerText,
            other.favoriteEraText,
            other.favoriteTopicsText,
            other.fanSinceYear,
            other.followListsVisible,
            other.counts,
            other.relationship,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        nickname,
        avatarPreset,
        bio,
        favoritePlayerText,
        favoriteEraText,
        favoriteTopicsText,
        fanSinceYear,
        followListsVisible,
        counts,
        relationship,
    ],);

  factory Profile.fromJson(Map<String, dynamic> json) => _$ProfileFromJson(json);

  Map<String, dynamic> toJson() => _$ProfileToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

