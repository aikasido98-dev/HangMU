//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'security_key_challenge.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SecurityKeyChallenge {
  /// Returns a new [SecurityKeyChallenge] instance.
  SecurityKeyChallenge({

    required  this.challengeId,

    required  this.publicKey,
  });

  @JsonKey(
    
    name: r'challenge_id',
    required: true,
    includeIfNull: false,
  )


  final String challengeId;



      /// PublicKeyCredentialRequestOptions dạng JSON (WebAuthn L3)
  @JsonKey(
    
    name: r'public_key',
    required: true,
    includeIfNull: false,
  )


  final Object publicKey;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is SecurityKeyChallenge &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeId,
            publicKey,
        ],
        [
            other.challengeId,
            other.publicKey,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeId,
        publicKey,
    ],);

  factory SecurityKeyChallenge.fromJson(Map<String, dynamic> json) => _$SecurityKeyChallengeFromJson(json);

  Map<String, dynamic> toJson() => _$SecurityKeyChallengeToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

