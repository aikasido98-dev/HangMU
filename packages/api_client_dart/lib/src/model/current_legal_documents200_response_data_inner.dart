//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'current_legal_documents200_response_data_inner.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CurrentLegalDocuments200ResponseDataInner {
  /// Returns a new [CurrentLegalDocuments200ResponseDataInner] instance.
  CurrentLegalDocuments200ResponseDataInner({

    required  this.docType,

    required  this.version,

    required  this.hash,

    required  this.effectiveAt,

    required  this.contentMd,
  });

  @JsonKey(
    
    name: r'doc_type',
    required: true,
    includeIfNull: false,
  )


  final String docType;



  @JsonKey(
    
    name: r'version',
    required: true,
    includeIfNull: false,
  )


  final String version;



  @JsonKey(
    
    name: r'hash',
    required: true,
    includeIfNull: false,
  )


  final String hash;



  @JsonKey(
    
    name: r'effective_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime effectiveAt;



  @JsonKey(
    
    name: r'content_md',
    required: true,
    includeIfNull: false,
  )


  final String contentMd;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is CurrentLegalDocuments200ResponseDataInner &&
      runtimeType == other.runtimeType &&
      equals(
        [
            docType,
            version,
            hash,
            effectiveAt,
            contentMd,
        ],
        [
            other.docType,
            other.version,
            other.hash,
            other.effectiveAt,
            other.contentMd,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        docType,
        version,
        hash,
        effectiveAt,
        contentMd,
    ],);

  factory CurrentLegalDocuments200ResponseDataInner.fromJson(Map<String, dynamic> json) => _$CurrentLegalDocuments200ResponseDataInnerFromJson(json);

  Map<String, dynamic> toJson() => _$CurrentLegalDocuments200ResponseDataInnerToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

