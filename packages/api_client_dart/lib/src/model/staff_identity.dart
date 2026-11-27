//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'staff_identity.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StaffIdentity {
  /// Returns a new [StaffIdentity] instance.
  StaffIdentity({

    required  this.id,

    required  this.displayName,

    required  this.status,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'display_name',
    required: true,
    includeIfNull: false,
  )


  final String displayName;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final StaffIdentityStatusEnum status;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StaffIdentity &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            displayName,
            status,
        ],
        [
            other.id,
            other.displayName,
            other.status,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        displayName,
        status,
    ],);

  factory StaffIdentity.fromJson(Map<String, dynamic> json) => _$StaffIdentityFromJson(json);

  Map<String, dynamic> toJson() => _$StaffIdentityToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum StaffIdentityStatusEnum {
@JsonValue(r'invited')
invited(r'invited'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'disabled')
disabled(r'disabled'),
@JsonValue(r'expired')
expired(r'expired'),
@JsonValue(r'sealed')
sealed_(r'sealed');

const StaffIdentityStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


