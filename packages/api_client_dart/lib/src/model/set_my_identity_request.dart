//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'set_my_identity_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SetMyIdentityRequest {
  /// Returns a new [SetMyIdentityRequest] instance.
  SetMyIdentityRequest({

    required  this.fullName,

    required  this.birthDate,
  });

  @JsonKey(
    
    name: r'full_name',
    required: true,
    includeIfNull: false,
  )


  final String fullName;



  @JsonKey(
    
    name: r'birth_date',
    required: true,
    includeIfNull: false,
  )


  final DateTime birthDate;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is SetMyIdentityRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            fullName,
            birthDate,
        ],
        [
            other.fullName,
            other.birthDate,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        fullName,
        birthDate,
    ],);

  factory SetMyIdentityRequest.fromJson(Map<String, dynamic> json) => _$SetMyIdentityRequestFromJson(json);

  Map<String, dynamic> toJson() => _$SetMyIdentityRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

