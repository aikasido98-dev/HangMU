//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'relationship.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Relationship {
  /// Returns a new [Relationship] instance.
  Relationship({

    required  this.following,

    required  this.followedBy,
  });

      /// Người xem đang theo dõi người này
  @JsonKey(
    
    name: r'following',
    required: true,
    includeIfNull: false,
  )


  final bool following;



      /// Người này đang theo dõi người xem
  @JsonKey(
    
    name: r'followed_by',
    required: true,
    includeIfNull: false,
  )


  final bool followedBy;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Relationship &&
      runtimeType == other.runtimeType &&
      equals(
        [
            following,
            followedBy,
        ],
        [
            other.following,
            other.followedBy,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        following,
        followedBy,
    ],);

  factory Relationship.fromJson(Map<String, dynamic> json) => _$RelationshipFromJson(json);

  Map<String, dynamic> toJson() => _$RelationshipToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

