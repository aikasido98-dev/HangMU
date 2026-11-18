//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'my_consents200_response_data_inner.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class MyConsents200ResponseDataInner {
  /// Returns a new [MyConsents200ResponseDataInner] instance.
  MyConsents200ResponseDataInner({

    required  this.type,

    required  this.granted,

    required  this.documentVersion,

    required  this.occurredAt,
  });

  @JsonKey(
    
    name: r'type',
    required: true,
    includeIfNull: false,
  )


  final String type;



  @JsonKey(
    
    name: r'granted',
    required: true,
    includeIfNull: false,
  )


  final bool granted;



  @JsonKey(
    
    name: r'document_version',
    required: true,
    includeIfNull: true,
  )


  final String? documentVersion;



  @JsonKey(
    
    name: r'occurred_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime occurredAt;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is MyConsents200ResponseDataInner &&
      runtimeType == other.runtimeType &&
      equals(
        [
            type,
            granted,
            documentVersion,
            occurredAt,
        ],
        [
            other.type,
            other.granted,
            other.documentVersion,
            other.occurredAt,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        type,
        granted,
        documentVersion,
        occurredAt,
    ],);

  factory MyConsents200ResponseDataInner.fromJson(Map<String, dynamic> json) => _$MyConsents200ResponseDataInnerFromJson(json);

  Map<String, dynamic> toJson() => _$MyConsents200ResponseDataInnerToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

