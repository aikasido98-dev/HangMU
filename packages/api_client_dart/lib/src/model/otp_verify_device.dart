//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'otp_verify_device.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OtpVerifyDevice {
  /// Returns a new [OtpVerifyDevice] instance.
  OtpVerifyDevice({

    required  this.platform,

     this.model,

     this.osVersion,

    required  this.appVersion,
  });

  @JsonKey(
    
    name: r'platform',
    required: true,
    includeIfNull: false,
  )


  final OtpVerifyDevicePlatformEnum platform;



  @JsonKey(
    
    name: r'model',
    required: false,
    includeIfNull: false,
  )


  final String? model;



  @JsonKey(
    
    name: r'os_version',
    required: false,
    includeIfNull: false,
  )


  final String? osVersion;



  @JsonKey(
    
    name: r'app_version',
    required: true,
    includeIfNull: false,
  )


  final String appVersion;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is OtpVerifyDevice &&
      runtimeType == other.runtimeType &&
      equals(
        [
            platform,
            model,
            osVersion,
            appVersion,
        ],
        [
            other.platform,
            other.model,
            other.osVersion,
            other.appVersion,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        platform,
        model,
        osVersion,
        appVersion,
    ],);

  factory OtpVerifyDevice.fromJson(Map<String, dynamic> json) => _$OtpVerifyDeviceFromJson(json);

  Map<String, dynamic> toJson() => _$OtpVerifyDeviceToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum OtpVerifyDevicePlatformEnum {
@JsonValue(r'ios')
ios(r'ios'),
@JsonValue(r'android')
android(r'android');

const OtpVerifyDevicePlatformEnum(this.value);

final String value;

@override
String toString() => value;
}


