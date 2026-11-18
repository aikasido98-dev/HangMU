//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/current_legal_documents200_response_data_inner.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'current_legal_documents200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CurrentLegalDocuments200Response {
  /// Returns a new [CurrentLegalDocuments200Response] instance.
  CurrentLegalDocuments200Response({

    required  this.data,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<CurrentLegalDocuments200ResponseDataInner> data;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is CurrentLegalDocuments200Response &&
      runtimeType == other.runtimeType &&
      equals(
        [
            data,
        ],
        [
            other.data,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        data,
    ],);

  factory CurrentLegalDocuments200Response.fromJson(Map<String, dynamic> json) => _$CurrentLegalDocuments200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$CurrentLegalDocuments200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

