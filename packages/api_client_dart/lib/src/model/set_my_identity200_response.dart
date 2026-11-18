//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'set_my_identity200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SetMyIdentity200Response {
  /// Returns a new [SetMyIdentity200Response] instance.
  SetMyIdentity200Response({

    required  this.nextStep,
  });

  @JsonKey(
    
    name: r'next_step',
    required: true,
    includeIfNull: false,
  )


  final SetMyIdentity200ResponseNextStepEnum nextStep;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is SetMyIdentity200Response &&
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

  factory SetMyIdentity200Response.fromJson(Map<String, dynamic> json) => _$SetMyIdentity200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$SetMyIdentity200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum SetMyIdentity200ResponseNextStepEnum {
@JsonValue(r'guardian')
guardian(r'guardian'),
@JsonValue(r'consents')
consents(r'consents');

const SetMyIdentity200ResponseNextStepEnum(this.value);

final String value;

@override
String toString() => value;
}


