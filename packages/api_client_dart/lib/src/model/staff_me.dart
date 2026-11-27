//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/staff_me_staff.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'staff_me.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StaffMe {
  /// Returns a new [StaffMe] instance.
  StaffMe({

    required  this.staff,

    required  this.roles,

    required  this.permissions,

    required  this.declaredUserId,

    required  this.sessionExpiresAt,
  });

  @JsonKey(
    
    name: r'staff',
    required: true,
    includeIfNull: false,
  )


  final StaffMeStaff staff;



  @JsonKey(
    
    name: r'roles',
    required: true,
    includeIfNull: false,
  )


  final List<StaffMeRolesEnum> roles;



  @JsonKey(
    
    name: r'permissions',
    required: true,
    includeIfNull: false,
  )


  final List<String> permissions;



      /// Tài khoản app của chính nhân sự (HM-ADM-513)
  @JsonKey(
    
    name: r'declared_user_id',
    required: true,
    includeIfNull: true,
  )


  final String? declaredUserId;



  @JsonKey(
    
    name: r'session_expires_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime sessionExpiresAt;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StaffMe &&
      runtimeType == other.runtimeType &&
      equals(
        [
            staff,
            roles,
            permissions,
            declaredUserId,
            sessionExpiresAt,
        ],
        [
            other.staff,
            other.roles,
            other.permissions,
            other.declaredUserId,
            other.sessionExpiresAt,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        staff,
        roles,
        permissions,
        declaredUserId,
        sessionExpiresAt,
    ],);

  factory StaffMe.fromJson(Map<String, dynamic> json) => _$StaffMeFromJson(json);

  Map<String, dynamic> toJson() => _$StaffMeToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum StaffMeRolesEnum {
@JsonValue(r'super_admin')
superAdmin(r'super_admin'),
@JsonValue(r'safety_lead')
safetyLead(r'safety_lead'),
@JsonValue(r'moderator')
moderator(r'moderator'),
@JsonValue(r'compliance_officer')
complianceOfficer(r'compliance_officer'),
@JsonValue(r'content_editor')
contentEditor(r'content_editor'),
@JsonValue(r'match_operator')
matchOperator(r'match_operator'),
@JsonValue(r'analyst')
analyst(r'analyst'),
@JsonValue(r'tech_ops')
techOps(r'tech_ops');

const StaffMeRolesEnum(this.value);

final String value;

@override
String toString() => value;
}


