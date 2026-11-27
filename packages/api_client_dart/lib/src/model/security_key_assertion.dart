//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'security_key_assertion.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SecurityKeyAssertion {
  /// Returns a new [SecurityKeyAssertion] instance.
  SecurityKeyAssertion({

    required  this.challengeId,

    required  this.credential,
  });

  @JsonKey(
    
    name: r'challenge_id',
    required: true,
    includeIfNull: false,
  )


  final String challengeId;



      /// PublicKeyCredential dạng JSON (WebAuthn L3)
  @JsonKey(
    
    name: r'credential',
    required: true,
    includeIfNull: false,
  )


  final Object credential;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is SecurityKeyAssertion &&
      runtimeType == other.runtimeType &&
      equals(
        [
            challengeId,
            credential,
        ],
        [
            other.challengeId,
            other.credential,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        challengeId,
        credential,
    ],);

  factory SecurityKeyAssertion.fromJson(Map<String, dynamic> json) => _$SecurityKeyAssertionFromJson(json);

  Map<String, dynamic> toJson() => _$SecurityKeyAssertionToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

