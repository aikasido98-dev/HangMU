//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'staff_activation_start.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StaffActivationStart {
  /// Returns a new [StaffActivationStart] instance.
  StaffActivationStart({

    required  this.token,
  });

  @JsonKey(
    
    name: r'token',
    required: true,
    includeIfNull: false,
  )


  final String token;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StaffActivationStart &&
      runtimeType == other.runtimeType &&
      equals(
        [
            token,
        ],
        [
            other.token,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        token,
    ],);

  factory StaffActivationStart.fromJson(Map<String, dynamic> json) => _$StaffActivationStartFromJson(json);

  Map<String, dynamic> toJson() => _$StaffActivationStartToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

