//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/limit_class.dart';
import 'package:hangmu_api/src/model/field_error.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'error_details.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ErrorDetails {
  /// Returns a new [ErrorDetails] instance.
  ErrorDetails({

     this.fields,

     this.currentVersion,

     this.limitClass,

     this.retryAfterSeconds,

     this.reasonCode,
  });

  @JsonKey(
    
    name: r'fields',
    required: false,
    includeIfNull: false,
  )


  final List<FieldError>? fields;



  @JsonKey(
    
    name: r'current_version',
    required: false,
    includeIfNull: false,
  )


  final int? currentVersion;



  @JsonKey(
    
    name: r'limit_class',
    required: false,
    includeIfNull: false,
  )


  final LimitClass? limitClass;



          // minimum: 1
  @JsonKey(
    
    name: r'retry_after_seconds',
    required: false,
    includeIfNull: false,
  )


  final int? retryAfterSeconds;



      /// Lý do hook kiểm duyệt chặn nội dung (COMM_CONTENT_BLOCKED)
  @JsonKey(
    
    name: r'reason_code',
    required: false,
    includeIfNull: false,
  )


  final String? reasonCode;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ErrorDetails &&
      runtimeType == other.runtimeType &&
      equals(
        [
            fields,
            currentVersion,
            limitClass,
            retryAfterSeconds,
            reasonCode,
        ],
        [
            other.fields,
            other.currentVersion,
            other.limitClass,
            other.retryAfterSeconds,
            other.reasonCode,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        fields,
        currentVersion,
        limitClass,
        retryAfterSeconds,
        reasonCode,
    ],);

  factory ErrorDetails.fromJson(Map<String, dynamic> json) => _$ErrorDetailsFromJson(json);

  Map<String, dynamic> toJson() => _$ErrorDetailsToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

