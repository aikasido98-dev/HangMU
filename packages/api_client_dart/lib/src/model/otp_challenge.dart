//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'otp_challenge.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OtpChallenge {
  /// Returns a new [OtpChallenge] instance.
  OtpChallenge({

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
      other is OtpChallenge &&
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

  factory OtpChallenge.fromJson(Map<String, dynamic> json) => _$OtpChallengeFromJson(json);

  Map<String, dynamic> toJson() => _$OtpChallengeToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

