//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'edit_post_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class EditPostRequest {
  /// Returns a new [EditPostRequest] instance.
  EditPostRequest({

    required  this.body,

     this.mentionUserIds,
  });

  @JsonKey(
    
    name: r'body',
    required: true,
    includeIfNull: false,
  )


  final String body;



  @JsonKey(
    
    name: r'mention_user_ids',
    required: false,
    includeIfNull: false,
  )


  final List<String>? mentionUserIds;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is EditPostRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            body,
            mentionUserIds,
        ],
        [
            other.body,
            other.mentionUserIds,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        body,
        mentionUserIds,
    ],);

  factory EditPostRequest.fromJson(Map<String, dynamic> json) => _$EditPostRequestFromJson(json);

  Map<String, dynamic> toJson() => _$EditPostRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

