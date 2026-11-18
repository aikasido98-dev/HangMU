//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'start_phone_change_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StartPhoneChangeRequest {
  /// Returns a new [StartPhoneChangeRequest] instance.
  StartPhoneChangeRequest({

    required  this.newPhone,
  });

  @JsonKey(
    
    name: r'new_phone',
    required: true,
    includeIfNull: false,
  )


  final String newPhone;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StartPhoneChangeRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            newPhone,
        ],
        [
            other.newPhone,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        newPhone,
    ],);

  factory StartPhoneChangeRequest.fromJson(Map<String, dynamic> json) => _$StartPhoneChangeRequestFromJson(json);

  Map<String, dynamic> toJson() => _$StartPhoneChangeRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

