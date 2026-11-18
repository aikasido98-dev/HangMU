//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'update_me_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class UpdateMeRequest {
  /// Returns a new [UpdateMeRequest] instance.
  UpdateMeRequest({

     this.nickname,

     this.avatarPreset,
  });

  @JsonKey(
    
    name: r'nickname',
    required: false,
    includeIfNull: false,
  )


  final String? nickname;



  @JsonKey(
    
    name: r'avatar_preset',
    required: false,
    includeIfNull: false,
  )


  final String? avatarPreset;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is UpdateMeRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            nickname,
            avatarPreset,
        ],
        [
            other.nickname,
            other.avatarPreset,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        nickname,
        avatarPreset,
    ],);

  factory UpdateMeRequest.fromJson(Map<String, dynamic> json) => _$UpdateMeRequestFromJson(json);

  Map<String, dynamic> toJson() => _$UpdateMeRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

