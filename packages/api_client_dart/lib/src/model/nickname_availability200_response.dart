//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'nickname_availability200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class NicknameAvailability200Response {
  /// Returns a new [NicknameAvailability200Response] instance.
  NicknameAvailability200Response({

    required  this.available,
  });

  @JsonKey(
    
    name: r'available',
    required: true,
    includeIfNull: false,
  )


  final bool available;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is NicknameAvailability200Response &&
      runtimeType == other.runtimeType &&
      equals(
        [
            available,
        ],
        [
            other.available,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        available,
    ],);

  factory NicknameAvailability200Response.fromJson(Map<String, dynamic> json) => _$NicknameAvailability200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$NicknameAvailability200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

