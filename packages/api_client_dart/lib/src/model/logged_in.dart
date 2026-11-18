//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/logged_in_user.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'logged_in.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class LoggedIn {
  /// Returns a new [LoggedIn] instance.
  LoggedIn({

    required  this.accessToken,

    required  this.refreshToken,

    required  this.expiresIn,

    required  this.nextStep,

    required  this.user,
  });

      /// JWT ES256 (03 §3.3)
  @JsonKey(
    
    name: r'access_token',
    required: true,
    includeIfNull: false,
  )


  final String accessToken;



  @JsonKey(
    
    name: r'refresh_token',
    required: true,
    includeIfNull: false,
  )


  final String refreshToken;



      /// Số giây tới khi access token hết hạn
  @JsonKey(
    
    name: r'expires_in',
    required: true,
    includeIfNull: false,
  )


  final int expiresIn;



  @JsonKey(
    
    name: r'next_step',
    required: true,
    includeIfNull: false,
  )


  final LoggedInNextStepEnum nextStep;



  @JsonKey(
    
    name: r'user',
    required: true,
    includeIfNull: false,
  )


  final LoggedInUser user;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is LoggedIn &&
      runtimeType == other.runtimeType &&
      equals(
        [
            accessToken,
            refreshToken,
            expiresIn,
            nextStep,
            user,
        ],
        [
            other.accessToken,
            other.refreshToken,
            other.expiresIn,
            other.nextStep,
            other.user,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        accessToken,
        refreshToken,
        expiresIn,
        nextStep,
        user,
    ],);

  factory LoggedIn.fromJson(Map<String, dynamic> json) => _$LoggedInFromJson(json);

  Map<String, dynamic> toJson() => _$LoggedInToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum LoggedInNextStepEnum {
@JsonValue(r'dob')
dob(r'dob'),
@JsonValue(r'guardian')
guardian(r'guardian'),
@JsonValue(r'consents')
consents(r'consents'),
@JsonValue(r'nickname')
nickname(r'nickname'),
@JsonValue(r'confirm_owner')
confirmOwner(r'confirm_owner'),
@JsonValue(r'none')
none(r'none');

const LoggedInNextStepEnum(this.value);

final String value;

@override
String toString() => value;
}


