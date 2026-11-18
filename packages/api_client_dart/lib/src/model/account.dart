//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'account.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Account {
  /// Returns a new [Account] instance.
  Account({

    required  this.phoneMasked,

    required  this.birthDateMasked,

    required  this.status,

    required  this.deletionScheduledFor,
  });

      /// Giữ đầu số và ba số cuối, ví dụ `+84 91* *** 678`
  @JsonKey(
    
    name: r'phone_masked',
    required: true,
    includeIfNull: true,
  )


  final String? phoneMasked;



      /// Chỉ giữ năm, ví dụ `**_/_**_/1995`
  @JsonKey(
    
    name: r'birth_date_masked',
    required: true,
    includeIfNull: true,
  )


  final String? birthDateMasked;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final AccountStatusEnum status;



  @JsonKey(
    
    name: r'deletion_scheduled_for',
    required: true,
    includeIfNull: true,
  )


  final DateTime? deletionScheduledFor;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Account &&
      runtimeType == other.runtimeType &&
      equals(
        [
            phoneMasked,
            birthDateMasked,
            status,
            deletionScheduledFor,
        ],
        [
            other.phoneMasked,
            other.birthDateMasked,
            other.status,
            other.deletionScheduledFor,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        phoneMasked,
        birthDateMasked,
        status,
        deletionScheduledFor,
    ],);

  factory Account.fromJson(Map<String, dynamic> json) => _$AccountFromJson(json);

  Map<String, dynamic> toJson() => _$AccountToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum AccountStatusEnum {
@JsonValue(r'pending_verification')
pendingVerification(r'pending_verification'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'restricted')
restricted(r'restricted'),
@JsonValue(r'suspended')
suspended(r'suspended'),
@JsonValue(r'deleted')
deleted(r'deleted');

const AccountStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


