//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'cursor_page.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CursorPage {
  /// Returns a new [CursorPage] instance.
  CursorPage({

    required  this.data,

    required  this.nextCursor,

    required  this.hasMore,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<Object> data;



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
      other is CursorPage &&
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

  factory CursorPage.fromJson(Map<String, dynamic> json) => _$CursorPageFromJson(json);

  Map<String, dynamic> toJson() => _$CursorPageToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

