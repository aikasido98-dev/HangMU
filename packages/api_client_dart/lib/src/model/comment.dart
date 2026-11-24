//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/content_status.dart';
import 'package:hangmu_api/src/model/author.dart';
import 'package:hangmu_api/src/model/audience_restriction.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'comment.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Comment {
  /// Returns a new [Comment] instance.
  Comment({

    required  this.id,

    required  this.postId,

    required  this.parentCommentId,

    required  this.kind,

     this.tombstone,

     this.author,

     this.body,

     this.status,

     this.audienceRestriction,

    required  this.replyCount,

     this.reactionCount,

     this.liked,

     this.version,

    required  this.createdAt,

     this.editedAt,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'post_id',
    required: true,
    includeIfNull: false,
  )


  final String postId;



  @JsonKey(
    
    name: r'parent_comment_id',
    required: true,
    includeIfNull: true,
  )


  final String? parentCommentId;



  @JsonKey(
    
    name: r'kind',
    required: true,
    includeIfNull: false,
  )


  final CommentKindEnum kind;



      /// Chỉ khi `kind = tombstone` (DEC-065 mục 6)
  @JsonKey(
    
    name: r'tombstone',
    required: false,
    includeIfNull: false,
  )


  final CommentTombstoneEnum? tombstone;



  @JsonKey(
    
    name: r'author',
    required: false,
    includeIfNull: false,
  )


  final Author? author;



  @JsonKey(
    
    name: r'body',
    required: false,
    includeIfNull: false,
  )


  final String? body;



  @JsonKey(
    
    name: r'status',
    required: false,
    includeIfNull: false,
  )


  final ContentStatus? status;



  @JsonKey(
    
    name: r'audience_restriction',
    required: false,
    includeIfNull: false,
  )


  final AudienceRestriction? audienceRestriction;



          // minimum: 0
  @JsonKey(
    
    name: r'reply_count',
    required: true,
    includeIfNull: false,
  )


  final int replyCount;



          // minimum: 0
  @JsonKey(
    
    name: r'reaction_count',
    required: false,
    includeIfNull: false,
  )


  final int? reactionCount;



  @JsonKey(
    
    name: r'liked',
    required: false,
    includeIfNull: false,
  )


  final bool? liked;



      /// Chỉ tác giả; cũng là ETag
          // minimum: 1
  @JsonKey(
    
    name: r'version',
    required: false,
    includeIfNull: false,
  )


  final int? version;



  @JsonKey(
    
    name: r'created_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime createdAt;



  @JsonKey(
    
    name: r'edited_at',
    required: false,
    includeIfNull: false,
  )


  final DateTime? editedAt;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Comment &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            postId,
            parentCommentId,
            kind,
            tombstone,
            author,
            body,
            status,
            audienceRestriction,
            replyCount,
            reactionCount,
            liked,
            version,
            createdAt,
            editedAt,
        ],
        [
            other.id,
            other.postId,
            other.parentCommentId,
            other.kind,
            other.tombstone,
            other.author,
            other.body,
            other.status,
            other.audienceRestriction,
            other.replyCount,
            other.reactionCount,
            other.liked,
            other.version,
            other.createdAt,
            other.editedAt,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        postId,
        parentCommentId,
        kind,
        tombstone,
        author,
        body,
        status,
        audienceRestriction,
        replyCount,
        reactionCount,
        liked,
        version,
        createdAt,
        editedAt,
    ],);

  factory Comment.fromJson(Map<String, dynamic> json) => _$CommentFromJson(json);

  Map<String, dynamic> toJson() => _$CommentToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum CommentKindEnum {
@JsonValue(r'comment')
comment(r'comment'),
@JsonValue(r'hidden_for_minor')
hiddenForMinor(r'hidden_for_minor'),
@JsonValue(r'tombstone')
tombstone(r'tombstone');

const CommentKindEnum(this.value);

final String value;

@override
String toString() => value;
}


/// Chỉ khi `kind = tombstone` (DEC-065 mục 6)
enum CommentTombstoneEnum {
@JsonValue(r'deleted')
deleted(r'deleted'),
@JsonValue(r'removed')
removed(r'removed'),
@JsonValue(r'unavailable')
unavailable(r'unavailable');

const CommentTombstoneEnum(this.value);

final String value;

@override
String toString() => value;
}


