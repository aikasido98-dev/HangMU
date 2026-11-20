//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'member_summary.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class MemberSummary {
  /// Returns a new [MemberSummary] instance.
  MemberSummary({

    required  this.id,

    required  this.nickname,

    required  this.avatarPreset,

    required  this.following,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'nickname',
    required: true,
    includeIfNull: false,
  )


  final String nickname;



  @JsonKey(
    
    name: r'avatar_preset',
    required: true,
    includeIfNull: false,
  )


  final String avatarPreset;



      /// Người xem đang theo dõi người này
  @JsonKey(
    
    name: r'following',
    required: true,
    includeIfNull: false,
  )


  final bool following;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is MemberSummary &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            nickname,
            avatarPreset,
            following,
        ],
        [
            other.id,
            other.nickname,
            other.avatarPreset,
            other.following,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        nickname,
        avatarPreset,
        following,
    ],);

  factory MemberSummary.fromJson(Map<String, dynamic> json) => _$MemberSummaryFromJson(json);

  Map<String, dynamic> toJson() => _$MemberSummaryToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

