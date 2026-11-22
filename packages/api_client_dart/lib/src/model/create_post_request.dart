//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'create_post_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CreatePostRequest {
  /// Returns a new [CreatePostRequest] instance.
  CreatePostRequest({

     this.body,

     this.mediaIds,

     this.mentionUserIds,
  });

  @JsonKey(
    
    name: r'body',
    required: false,
    includeIfNull: false,
  )


  final String? body;



  @JsonKey(
    
    name: r'media_ids',
    required: false,
    includeIfNull: false,
  )


  final List<String>? mediaIds;



  @JsonKey(
    
    name: r'mention_user_ids',
    required: false,
    includeIfNull: false,
  )


  final List<String>? mentionUserIds;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is CreatePostRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            body,
            mediaIds,
            mentionUserIds,
        ],
        [
            other.body,
            other.mediaIds,
            other.mentionUserIds,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        body,
        mediaIds,
        mentionUserIds,
    ],);

  factory CreatePostRequest.fromJson(Map<String, dynamic> json) => _$CreatePostRequestFromJson(json);

  Map<String, dynamic> toJson() => _$CreatePostRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

