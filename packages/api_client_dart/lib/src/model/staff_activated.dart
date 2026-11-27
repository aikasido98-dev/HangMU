//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/staff_identity.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'staff_activated.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StaffActivated {
  /// Returns a new [StaffActivated] instance.
  StaffActivated({

    required  this.staff,
  });

  @JsonKey(
    
    name: r'staff',
    required: true,
    includeIfNull: false,
  )


  final StaffIdentity staff;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StaffActivated &&
      runtimeType == other.runtimeType &&
      equals(
        [
            staff,
        ],
        [
            other.staff,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        staff,
    ],);

  factory StaffActivated.fromJson(Map<String, dynamic> json) => _$StaffActivatedFromJson(json);

  Map<String, dynamic> toJson() => _$StaffActivatedToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

