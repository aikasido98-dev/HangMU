//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/phone_change_pair.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'start_phone_change200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StartPhoneChange200Response {
  /// Returns a new [StartPhoneChange200Response] instance.
  StartPhoneChange200Response({

    required  this.challengeIds,

    required  this.resendAfterSeconds,
  });

  @JsonKey(
    
    name: r'challenge_ids',
    required: true,
    includeIfNull: false,
  )


  final PhoneChangePair challengeIds;



          // minimum: 0
  @JsonKey(
    
    name: r'resend_after_seconds',
    required: true,
    includeIfNull: false,
  )


  final int resendAfterSeconds;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StartPhoneChange200Response &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeIds,
            resendAfterSeconds,
        ],
        [
            other.challengeIds,
            other.resendAfterSeconds,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeIds,
        resendAfterSeconds,
    ],);

  factory StartPhoneChange200Response.fromJson(Map<String, dynamic> json) => _$StartPhoneChange200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$StartPhoneChange200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

