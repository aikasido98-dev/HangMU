//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'logged_in_user.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class LoggedInUser {
  /// Returns a new [LoggedInUser] instance.
  LoggedInUser({

    required  this.id,

    required  this.status,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final LoggedInUserStatusEnum status;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is LoggedInUser &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            status,
        ],
        [
            other.id,
            other.status,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        status,
    ],);

  factory LoggedInUser.fromJson(Map<String, dynamic> json) => _$LoggedInUserFromJson(json);

  Map<String, dynamic> toJson() => _$LoggedInUserToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum LoggedInUserStatusEnum {
@JsonValue(r'pending_verification')
pendingVerification(r'pending_verification'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'restricted')
restricted(r'restricted'),
@JsonValue(r'suspended')
suspended(r'suspended');

const LoggedInUserStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


