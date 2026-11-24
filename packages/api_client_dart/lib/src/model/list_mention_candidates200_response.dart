//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/author.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'list_mention_candidates200_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ListMentionCandidates200Response {
  /// Returns a new [ListMentionCandidates200Response] instance.
  ListMentionCandidates200Response({

    required  this.data,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<Author> data;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ListMentionCandidates200Response &&
      runtimeType == other.runtimeType &&
      equals(
        [
            data,
        ],
        [
            other.data,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        data,
    ],);

  factory ListMentionCandidates200Response.fromJson(Map<String, dynamic> json) => _$ListMentionCandidates200ResponseFromJson(json);

  Map<String, dynamic> toJson() => _$ListMentionCandidates200ResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

