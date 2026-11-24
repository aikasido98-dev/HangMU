//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/comment.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'comment_page.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CommentPage {
  /// Returns a new [CommentPage] instance.
  CommentPage({

    required  this.data,

    required  this.nextCursor,

    required  this.hasMore,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<Comment> data;



  @JsonKey(
    
    name: r'next_cursor',
    required: true,
    includeIfNull: true,
  )


  final String? nextCursor;



  @JsonKey(
    
    name: r'has_more',
    required: true,
    includeIfNull: false,
  )


  final bool hasMore;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is CommentPage &&
      runtimeType == other.runtimeType &&
      equals(
        [
            data,
            nextCursor,
            hasMore,
        ],
        [
            other.data,
            other.nextCursor,
            other.hasMore,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        data,
        nextCursor,
        hasMore,
    ],);

  factory CommentPage.fromJson(Map<String, dynamic> json) => _$CommentPageFromJson(json);

  Map<String, dynamic> toJson() => _$CommentPageToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

