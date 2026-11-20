//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/member_summary.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'member_page.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class MemberPage {
  /// Returns a new [MemberPage] instance.
  MemberPage({

    required  this.data,

    required  this.nextCursor,

    required  this.hasMore,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<MemberSummary> data;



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
      other is MemberPage &&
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

  factory MemberPage.fromJson(Map<String, dynamic> json) => _$MemberPageFromJson(json);

  Map<String, dynamic> toJson() => _$MemberPageToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

