//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'my_counts.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class MyCounts {
  /// Returns a new [MyCounts] instance.
  MyCounts({

    required  this.followers,

    required  this.following,

    required  this.posts,
  });

          // minimum: 0
  @JsonKey(
    
    name: r'followers',
    required: true,
    includeIfNull: false,
  )


  final int followers;



          // minimum: 0
  @JsonKey(
    
    name: r'following',
    required: true,
    includeIfNull: false,
  )


  final int following;



          // minimum: 0
  @JsonKey(
    
    name: r'posts',
    required: true,
    includeIfNull: false,
  )


  final int posts;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is MyCounts &&
      runtimeType == other.runtimeType &&
      equals(
        [
            followers,
            following,
            posts,
        ],
        [
            other.followers,
            other.following,
            other.posts,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        followers,
        following,
        posts,
    ],);

  factory MyCounts.fromJson(Map<String, dynamic> json) => _$MyCountsFromJson(json);

  Map<String, dynamic> toJson() => _$MyCountsToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

