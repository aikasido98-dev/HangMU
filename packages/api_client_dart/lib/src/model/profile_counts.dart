//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'profile_counts.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ProfileCounts {
  /// Returns a new [ProfileCounts] instance.
  ProfileCounts({

    required  this.followers,

    required  this.following,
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




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ProfileCounts &&
      runtimeType == other.runtimeType &&
      equals(
        [
            followers,
            following,
        ],
        [
            other.followers,
            other.following,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        followers,
        following,
    ],);

  factory ProfileCounts.fromJson(Map<String, dynamic> json) => _$ProfileCountsFromJson(json);

  Map<String, dynamic> toJson() => _$ProfileCountsToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

