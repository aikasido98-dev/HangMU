//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'confirm_owner_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ConfirmOwnerRequest {
  /// Returns a new [ConfirmOwnerRequest] instance.
  ConfirmOwnerRequest({

    required  this.decision,
  });

  @JsonKey(
    
    name: r'decision',
    required: true,
    includeIfNull: false,
  )


  final ConfirmOwnerRequestDecisionEnum decision;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ConfirmOwnerRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            decision,
        ],
        [
            other.decision,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        decision,
    ],);

  factory ConfirmOwnerRequest.fromJson(Map<String, dynamic> json) => _$ConfirmOwnerRequestFromJson(json);

  Map<String, dynamic> toJson() => _$ConfirmOwnerRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum ConfirmOwnerRequestDecisionEnum {
@JsonValue(r'mine')
mine(r'mine'),
@JsonValue(r'not_mine')
notMine(r'not_mine');

const ConfirmOwnerRequestDecisionEnum(this.value);

final String value;

@override
String toString() => value;
}


