//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'create_comment_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CreateCommentRequest {
  /// Returns a new [CreateCommentRequest] instance.
  CreateCommentRequest({

    required  this.body,

     this.parentCommentId,

     this.mentionUserIds,
  });

  @JsonKey(
    
    name: r'body',
    required: true,
    includeIfNull: false,
  )


  final String body;



  @JsonKey(
    
    name: r'parent_comment_id',
    required: false,
    includeIfNull: false,
  )


  final String? parentCommentId;



  @JsonKey(
    
    name: r'mention_user_ids',
    required: false,
    includeIfNull: false,
  )


  final List<String>? mentionUserIds;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is CreateCommentRequest &&
      runtimeType == other.runtimeType &&
      equals(
        [
            body,
            parentCommentId,
            mentionUserIds,
        ],
        [
            other.body,
            other.parentCommentId,
            other.mentionUserIds,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        body,
        parentCommentId,
        mentionUserIds,
    ],);

  factory CreateCommentRequest.fromJson(Map<String, dynamic> json) => _$CreateCommentRequestFromJson(json);

  Map<String, dynamic> toJson() => _$CreateCommentRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

