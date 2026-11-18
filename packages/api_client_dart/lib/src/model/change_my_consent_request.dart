//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'change_my_consent_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ChangeMyConsentRequest {
  /// Returns a new [ChangeMyConsentRequest] instance.
  ChangeMyConsentRequest({

    required  this.action,

     this.documentVersion,

     this.surface,
  });

  @JsonKey(
    
    name: r'action',
    required: true,
    includeIfNull: false,
  )


  final ChangeMyConsentRequestActionEnum action;



  @JsonKey(
    
    name: r'document_version',
    required: false,
    includeIfNull: false,
  )


  final String? documentVersion;



      /// Mã màn hình nơi người dùng đồng ý (AUTH-09, LEGAL-03, PRIV-03…)
  @JsonKey(
    
    name: r'surface',
    required: false,
    includeIfNull: false,
  )


  final String? surface;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ChangeMyConsentRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            action,
            documentVersion,
            surface,
        ],
        [
            other.action,
            other.documentVersion,
            other.surface,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        action,
        documentVersion,
        surface,
    ],);

  factory ChangeMyConsentRequest.fromJson(Map<String, dynamic> json) => _$ChangeMyConsentRequestFromJson(json);

  Map<String, dynamic> toJson() => _$ChangeMyConsentRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum ChangeMyConsentRequestActionEnum {
@JsonValue(r'grant')
grant(r'grant'),
@JsonValue(r'withdraw')
withdraw(r'withdraw');

const ChangeMyConsentRequestActionEnum(this.value);

final String value;

@override
String toString() => value;
}


