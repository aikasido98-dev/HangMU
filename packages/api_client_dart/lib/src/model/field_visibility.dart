//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/visibility.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'field_visibility.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class FieldVisibility {
  /// Returns a new [FieldVisibility] instance.
  FieldVisibility({

    required  this.bio,

    required  this.favoritePlayerText,

    required  this.favoriteEraText,

    required  this.favoriteTopicsText,

    required  this.fanSinceYear,

    required  this.followLists,

    required  this.predictionStats,
  });

  @JsonKey(
    
    name: r'bio',
    required: true,
    includeIfNull: false,
  )


  final Visibility bio;



  @JsonKey(
    
    name: r'favorite_player_text',
    required: true,
    includeIfNull: false,
  )


  final Visibility favoritePlayerText;



  @JsonKey(
    
    name: r'favorite_era_text',
    required: true,
    includeIfNull: false,
  )


  final Visibility favoriteEraText;



  @JsonKey(
    
    name: r'favorite_topics_text',
    required: true,
    includeIfNull: false,
  )


  final Visibility favoriteTopicsText;



  @JsonKey(
    
    name: r'fan_since_year',
    required: true,
    includeIfNull: false,
  )


  final Visibility fanSinceYear;



  @JsonKey(
    
    name: r'follow_lists',
    required: true,
    includeIfNull: false,
  )


  final Visibility followLists;



  @JsonKey(
    
    name: r'prediction_stats',
    required: true,
    includeIfNull: false,
  )


  final Visibility predictionStats;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is FieldVisibility &&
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

  factory FieldVisibility.fromJson(Map<String, dynamic> json) => _$FieldVisibilityFromJson(json);

  Map<String, dynamic> toJson() => _$FieldVisibilityToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

