//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/otp_verify_device.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'otp_verify.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OtpVerify {
  /// Returns a new [OtpVerify] instance.
  OtpVerify({

    required  this.challengeId,

    required  this.code,

    required  this.installationId,

    required  this.device,
  });

  @JsonKey(
    
    name: r'challenge_id',
    required: true,
    includeIfNull: false,
  )


  final String challengeId;



  @JsonKey(
    
    name: r'code',
    required: true,
    includeIfNull: false,
  )


  final String code;



  @JsonKey(
    
    name: r'installation_id',
    required: true,
    includeIfNull: false,
  )


  final String installationId;



  @JsonKey(
    
    name: r'device',
    required: true,
    includeIfNull: false,
  )


  final OtpVerifyDevice device;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is OtpVerify &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeId,
            code,
            installationId,
            device,
        ],
        [
            other.challengeId,
            other.code,
            other.installationId,
            other.device,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeId,
        code,
        installationId,
        device,
    ],);

  factory OtpVerify.fromJson(Map<String, dynamic> json) => _$OtpVerifyFromJson(json);

  Map<String, dynamic> toJson() => _$OtpVerifyToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

