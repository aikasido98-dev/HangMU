//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/staff_role.dart';
import 'package:hangmu_api/src/model/staff_identity.dart';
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

    required  this.sessionIdleSeconds,
  });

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



      /// Không có request nào trong khoảng này thì phiên hết (S5); portal đếm ngược đồng hồ phiên của mọi màn (19.5) tới lúc sớm hơn trong hai mốc
          // minimum: 1
  @JsonKey(
    
    name: r'session_idle_seconds',
    required: true,
    includeIfNull: false,
  )


  final int sessionIdleSeconds;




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
            sessionIdleSeconds,
        ],
        [
            other.staff,
            other.roles,
            other.permissions,
            other.declaredUserId,
            other.sessionExpiresAt,
            other.sessionIdleSeconds,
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
        sessionIdleSeconds,
    ],);

  factory StaffMe.fromJson(Map<String, dynamic> json) => _$StaffMeFromJson(json);

  Map<String, dynamic> toJson() => _$StaffMeToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

