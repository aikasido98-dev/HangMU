//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'otp_start.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OtpStart {
  /// Returns a new [OtpStart] instance.
  OtpStart({

    required  this.phone,

     this.inviteCode,

    required  this.installationId,

     this.attestation,
  });

      /// Số di động Việt Nam như người dùng nhập; server chuẩn hóa E.164 (HM-AUTH-002)
  @JsonKey(
    
    name: r'phone',
    required: true,
    includeIfNull: false,
  )


  final String phone;



  @JsonKey(
    
    name: r'invite_code',
    required: false,
    includeIfNull: false,
  )


  final String? inviteCode;



  @JsonKey(
    
    name: r'installation_id',
    required: true,
    includeIfNull: false,
  )


  final String installationId;



      /// App Attest hoặc Play Integrity; chỉ là tín hiệu rủi ro (DEC-044)
  @JsonKey(
    
    name: r'attestation',
    required: false,
    includeIfNull: false,
  )


  final String? attestation;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is OtpStart &&
      runtimeType == other.runtimeType &&
      equals(
        [
            phone,
            inviteCode,
            installationId,
            attestation,
        ],
        [
            other.phone,
            other.inviteCode,
            other.installationId,
            other.attestation,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        phone,
        inviteCode,
        installationId,
        attestation,
    ],);

  factory OtpStart.fromJson(Map<String, dynamic> json) => _$OtpStartFromJson(json);

  Map<String, dynamic> toJson() => _$OtpStartToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

