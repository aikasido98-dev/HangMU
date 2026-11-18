//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'inline_object.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class InlineObject {
  /// Returns a new [InlineObject] instance.
  InlineObject({

    required  this.challengeId,

    required  this.resendAfterSeconds,
  });

  @JsonKey(
    
    name: r'challenge_id',
    required: true,
    includeIfNull: false,
  )


  final String challengeId;



          // minimum: 0
  @JsonKey(
    
    name: r'resend_after_seconds',
    required: true,
    includeIfNull: false,
  )


  final int resendAfterSeconds;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is InlineObject &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeId,
            resendAfterSeconds,
        ],
        [
            other.challengeId,
            other.resendAfterSeconds,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeId,
        resendAfterSeconds,
    ],);

  factory InlineObject.fromJson(Map<String, dynamic> json) => _$InlineObjectFromJson(json);

  Map<String, dynamic> toJson() => _$InlineObjectToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

