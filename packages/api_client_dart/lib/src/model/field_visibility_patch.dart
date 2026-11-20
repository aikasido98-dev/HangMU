//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/visibility.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'field_visibility_patch.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class FieldVisibilityPatch {
  /// Returns a new [FieldVisibilityPatch] instance.
  FieldVisibilityPatch({

     this.bio,

     this.favoritePlayerText,

     this.favoriteEraText,

     this.favoriteTopicsText,

     this.fanSinceYear,

     this.followLists,

     this.predictionStats,
  });

  @JsonKey(
    
    name: r'bio',
    required: false,
    includeIfNull: false,
  )


  final Visibility? bio;



  @JsonKey(
    
    name: r'favorite_player_text',
    required: false,
    includeIfNull: false,
  )


  final Visibility? favoritePlayerText;



  @JsonKey(
    
    name: r'favorite_era_text',
    required: false,
    includeIfNull: false,
  )


  final Visibility? favoriteEraText;



  @JsonKey(
    
    name: r'favorite_topics_text',
    required: false,
    includeIfNull: false,
  )


  final Visibility? favoriteTopicsText;



  @JsonKey(
    
    name: r'fan_since_year',
    required: false,
    includeIfNull: false,
  )


  final Visibility? fanSinceYear;



  @JsonKey(
    
    name: r'follow_lists',
    required: false,
    includeIfNull: false,
  )


  final Visibility? followLists;



  @JsonKey(
    
    name: r'prediction_stats',
    required: false,
    includeIfNull: false,
  )


  final Visibility? predictionStats;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is FieldVisibilityPatch &&
      runtimeType == other.runtimeType &&
      equals(
        [
            bio,
            favoritePlayerText,
            favoriteEraText,
            favoriteTopicsText,
            fanSinceYear,
            followLists,
            predictionStats,
        ],
        [
            other.bio,
            other.favoritePlayerText,
            other.favoriteEraText,
            other.favoriteTopicsText,
            other.fanSinceYear,
            other.followLists,
            other.predictionStats,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        bio,
        favoritePlayerText,
        favoriteEraText,
        favoriteTopicsText,
        fanSinceYear,
        followLists,
        predictionStats,
    ],);

  factory FieldVisibilityPatch.fromJson(Map<String, dynamic> json) => _$FieldVisibilityPatchFromJson(json);

  Map<String, dynamic> toJson() => _$FieldVisibilityPatchToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

