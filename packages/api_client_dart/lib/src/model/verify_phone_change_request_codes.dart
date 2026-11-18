//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'verify_phone_change_request_codes.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class VerifyPhoneChangeRequestCodes {
  /// Returns a new [VerifyPhoneChangeRequestCodes] instance.
  VerifyPhoneChangeRequestCodes({

    required  this.new_,

    required  this.old,
  });

  @JsonKey(
    
    name: r'new',
    required: true,
    includeIfNull: false,
  )


  final String new_;



  @JsonKey(
    
    name: r'old',
    required: true,
    includeIfNull: false,
  )


  final String old;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is VerifyPhoneChangeRequestCodes &&
      runtimeType == other.runtimeType &&
      equals(
        [
            new_,
            old,
        ],
        [
            other.new_,
            other.old,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        new_,
        old,
    ],);

  factory VerifyPhoneChangeRequestCodes.fromJson(Map<String, dynamic> json) => _$VerifyPhoneChangeRequestCodesFromJson(json);

  Map<String, dynamic> toJson() => _$VerifyPhoneChangeRequestCodesToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

