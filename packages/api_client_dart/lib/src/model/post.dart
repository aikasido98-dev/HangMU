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

part 'post.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Post {
  /// Returns a new [Post] instance.
  Post({

    required  this.id,

    required  this.author,

    required  this.body,

    required  this.status,

    required  this.audienceRestriction,

    required  this.commentsLocked,

    required  this.commentCount,

    required  this.reactionCount,

    required  this.liked,

     this.version,

     this.createdAt,

    required  this.publishedAt,

    required  this.editedAt,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'author',
    required: true,
    includeIfNull: false,
  )


  final Author author;



  @JsonKey(
    
    name: r'body',
    required: true,
    includeIfNull: false,
  )


  final String body;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final ContentStatus status;



  @JsonKey(
    
    name: r'audience_restriction',
    required: true,
    includeIfNull: false,
  )


  final AudienceRestriction audienceRestriction;



  @JsonKey(
    
    name: r'comments_locked',
    required: true,
    includeIfNull: false,
  )


  final bool commentsLocked;



      /// Số bình luận đã đăng, mọi cấp; như nhau với mọi người xem (R9)
          // minimum: 0
  @JsonKey(
    
    name: r'comment_count',
    required: true,
    includeIfNull: false,
  )


  final int commentCount;



          // minimum: 0
  @JsonKey(
    
    name: r'reaction_count',
    required: true,
    includeIfNull: false,
  )


  final int reactionCount;



      /// Người xem đang Like bài
  @JsonKey(
    
    name: r'liked',
    required: true,
    includeIfNull: false,
  )


  final bool liked;



      /// Chỉ tác giả; cũng là ETag
          // minimum: 1
  @JsonKey(
    
    name: r'version',
    required: false,
    includeIfNull: false,
  )


  final int? version;



      /// Chỉ tác giả
  @JsonKey(
    
    name: r'created_at',
    required: false,
    includeIfNull: false,
  )


  final DateTime? createdAt;



      /// Thời gian hiển thị cho người khác; null khi chưa đăng
  @JsonKey(
    
    name: r'published_at',
    required: true,
    includeIfNull: true,
  )


  final DateTime? publishedAt;



      /// Có giá trị thì hiện nhãn \"Đã chỉnh sửa\". Người khác chỉ thấy khi bài được sửa sau lúc đăng (DEC-065 mục 16)
  @JsonKey(
    
    name: r'edited_at',
    required: true,
    includeIfNull: true,
  )


  final DateTime? editedAt;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Post &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            author,
            body,
            status,
            audienceRestriction,
            commentsLocked,
            commentCount,
            reactionCount,
            liked,
            version,
            createdAt,
            publishedAt,
            editedAt,
        ],
        [
            other.id,
            other.author,
            other.body,
            other.status,
            other.audienceRestriction,
            other.commentsLocked,
            other.commentCount,
            other.reactionCount,
            other.liked,
            other.version,
            other.createdAt,
            other.publishedAt,
            other.editedAt,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        author,
        body,
        status,
        audienceRestriction,
        commentsLocked,
        commentCount,
        reactionCount,
        liked,
        version,
        createdAt,
        publishedAt,
        editedAt,
    ],);

  factory Post.fromJson(Map<String, dynamic> json) => _$PostFromJson(json);

  Map<String, dynamic> toJson() => _$PostToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

