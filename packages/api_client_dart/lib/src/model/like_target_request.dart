//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'like_target_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class LikeTargetRequest {
  /// Returns a new [LikeTargetRequest] instance.
  LikeTargetRequest({

     this.reactionType,
  });

  @JsonKey(
    
    name: r'reaction_type',
    required: false,
    includeIfNull: false,
  )


  final LikeTargetRequestReactionTypeEnum? reactionType;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is LikeTargetRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            reactionType,
        ],
        [
            other.reactionType,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        reactionType,
    ],);

  factory LikeTargetRequest.fromJson(Map<String, dynamic> json) => _$LikeTargetRequestFromJson(json);

  Map<String, dynamic> toJson() => _$LikeTargetRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum LikeTargetRequestReactionTypeEnum {
@JsonValue(r'like')
like(r'like');

const LikeTargetRequestReactionTypeEnum(this.value);

final String value;

@override
String toString() => value;
}


