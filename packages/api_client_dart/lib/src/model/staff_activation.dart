//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'staff_activation.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StaffActivation {
  /// Returns a new [StaffActivation] instance.
  StaffActivation({

    required  this.token,

    required  this.activationCode,

    required  this.challengeId,

    required  this.attestation,

     this.declaredUserId,
  });

  @JsonKey(
    
    name: r'token',
    required: true,
    includeIfNull: false,
  )


  final String token;



  @JsonKey(
    
    name: r'activation_code',
    required: true,
    includeIfNull: false,
  )


  final String activationCode;



  @JsonKey(
    
    name: r'challenge_id',
    required: true,
    includeIfNull: false,
  )


  final String challengeId;



      /// PublicKeyCredential dạng JSON (WebAuthn L3)
  @JsonKey(
    
    name: r'attestation',
    required: true,
    includeIfNull: false,
  )


  final Object attestation;



  @JsonKey(
    
    name: r'declared_user_id',
    required: false,
    includeIfNull: false,
  )


  final String? declaredUserId;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StaffActivation &&
      runtimeType == other.runtimeType &&
      equals(
        [
            token,
            activationCode,
            challengeId,
            attestation,
            declaredUserId,
        ],
        [
            other.token,
            other.activationCode,
            other.challengeId,
            other.attestation,
            other.declaredUserId,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        token,
        activationCode,
        challengeId,
        attestation,
        declaredUserId,
    ],);

  factory StaffActivation.fromJson(Map<String, dynamic> json) => _$StaffActivationFromJson(json);

  Map<String, dynamic> toJson() => _$StaffActivationToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

