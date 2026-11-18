//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/my_consents200_response_data_inner.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'my_consents200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class MyConsents200Response {
  /// Returns a new [MyConsents200Response] instance.
  MyConsents200Response({

    required  this.data,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<MyConsents200ResponseDataInner> data;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is MyConsents200Response &&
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

  factory MyConsents200Response.fromJson(Map<String, dynamic> json) => _$MyConsents200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$MyConsents200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

