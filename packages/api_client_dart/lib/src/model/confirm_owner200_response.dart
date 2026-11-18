//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'confirm_owner200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ConfirmOwner200Response {
  /// Returns a new [ConfirmOwner200Response] instance.
  ConfirmOwner200Response({

    required  this.nextStep,
  });

  @JsonKey(
    
    name: r'next_step',
    required: true,
    includeIfNull: false,
  )


  final ConfirmOwner200ResponseNextStepEnum nextStep;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ConfirmOwner200Response &&
      runtimeType == other.runtimeType &&
      equals(
        [
            nextStep,
        ],
        [
            other.nextStep,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        nextStep,
    ],);

  factory ConfirmOwner200Response.fromJson(Map<String, dynamic> json) => _$ConfirmOwner200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$ConfirmOwner200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum ConfirmOwner200ResponseNextStepEnum {
@JsonValue(r'dob')
dob(r'dob'),
@JsonValue(r'guardian')
guardian(r'guardian'),
@JsonValue(r'consents')
consents(r'consents'),
@JsonValue(r'nickname')
nickname(r'nickname'),
@JsonValue(r'none')
none(r'none');

const ConfirmOwner200ResponseNextStepEnum(this.value);

final String value;

@override
String toString() => value;
}


