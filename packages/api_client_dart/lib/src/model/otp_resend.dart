//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'otp_resend.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OtpResend {
  /// Returns a new [OtpResend] instance.
  OtpResend({

    required  this.challengeId,
  });

  @JsonKey(
    
    name: r'challenge_id',
    required: true,
    includeIfNull: false,
  )


  final String challengeId;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is OtpResend &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeId,
        ],
        [
            other.challengeId,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeId,
    ],);

  factory OtpResend.fromJson(Map<String, dynamic> json) => _$OtpResendFromJson(json);

  Map<String, dynamic> toJson() => _$OtpResendToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

