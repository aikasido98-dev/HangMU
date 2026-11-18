//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/error_details.dart';
import 'package:hangmu_api/src/model/error_code.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'error.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Error {
  /// Returns a new [Error] instance.
  Error({

    required  this.code,

    required  this.message,

    required  this.details,

    required  this.requestId,
  });

  @JsonKey(
    
    name: r'code',
    required: true,
    includeIfNull: false,
  )


  final ErrorCode code;



      /// Chỉ dùng cho log; client hiển thị chuỗi tiếng Việt theo `code` (ASM-388)
  @JsonKey(
    
    name: r'message',
    required: true,
    includeIfNull: false,
  )


  final String message;



  @JsonKey(
    
    name: r'details',
    required: true,
    includeIfNull: true,
  )


  final ErrorDetails? details;



  @JsonKey(
    
    name: r'request_id',
    required: true,
    includeIfNull: true,
  )


  final String? requestId;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Error &&
      runtimeType == other.runtimeType &&
      equals(
        [
            code,
            message,
            details,
            requestId,
        ],
        [
            other.code,
            other.message,
            other.details,
            other.requestId,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        code,
        message,
        details,
        requestId,
    ],);

  factory Error.fromJson(Map<String, dynamic> json) => _$ErrorFromJson(json);

  Map<String, dynamic> toJson() => _$ErrorToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

