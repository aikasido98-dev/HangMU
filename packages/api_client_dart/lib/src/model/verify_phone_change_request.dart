//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/verify_phone_change_request_codes.dart';
import 'package:hangmu_api/src/model/phone_change_pair.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'verify_phone_change_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class VerifyPhoneChangeRequest {
  /// Returns a new [VerifyPhoneChangeRequest] instance.
  VerifyPhoneChangeRequest({

    required  this.challengeIds,

    required  this.codes,
  });

  @JsonKey(
    
    name: r'challenge_ids',
    required: true,
    includeIfNull: false,
  )


  final PhoneChangePair challengeIds;



  @JsonKey(
    
    name: r'codes',
    required: true,
    includeIfNull: false,
  )


  final VerifyPhoneChangeRequestCodes codes;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is VerifyPhoneChangeRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeIds,
            codes,
        ],
        [
            other.challengeIds,
            other.codes,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeIds,
        codes,
    ],);

  factory VerifyPhoneChangeRequest.fromJson(Map<String, dynamic> json) => _$VerifyPhoneChangeRequestFromJson(json);

  Map<String, dynamic> toJson() => _$VerifyPhoneChangeRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

