//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/staff_role.dart';
import 'package:hangmu_api/src/model/staff_identity.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'staff_signed_in.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StaffSignedIn {
  /// Returns a new [StaffSignedIn] instance.
  StaffSignedIn({

    required  this.sessionToken,

    required  this.sessionExpiresAt,

    required  this.staff,

    required  this.roles,

    required  this.permissions,
  });

      /// Chỉ BFF giữ
  @JsonKey(
    
    name: r'session_token',
    required: true,
    includeIfNull: false,
  )


  final String sessionToken;



  @JsonKey(
    
    name: r'session_expires_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime sessionExpiresAt;



  @JsonKey(
    
    name: r'staff',
    required: true,
    includeIfNull: false,
  )


  final StaffIdentity staff;



  @JsonKey(
    
    name: r'roles',
    required: true,
    includeIfNull: false,
  )


  final List<StaffRole> roles;



  @JsonKey(
    
    name: r'permissions',
    required: true,
    includeIfNull: false,
  )


  final List<String> permissions;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StaffSignedIn &&
      runtimeType == other.runtimeType &&
      equals(
        [
            sessionToken,
            sessionExpiresAt,
            staff,
            roles,
            permissions,
        ],
        [
            other.sessionToken,
            other.sessionExpiresAt,
            other.staff,
            other.roles,
            other.permissions,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        sessionToken,
        sessionExpiresAt,
        staff,
        roles,
        permissions,
    ],);

  factory StaffSignedIn.fromJson(Map<String, dynamic> json) => _$StaffSignedInFromJson(json);

  Map<String, dynamic> toJson() => _$StaffSignedInToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

