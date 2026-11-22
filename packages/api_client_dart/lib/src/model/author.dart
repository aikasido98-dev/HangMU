//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'author.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class Author {
  /// Returns a new [Author] instance.
  Author({

    required  this.id,

    required  this.nickname,

    required  this.avatarPreset,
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




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is Author &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            nickname,
            avatarPreset,
        ],
        [
            other.id,
            other.nickname,
            other.avatarPreset,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        nickname,
        avatarPreset,
    ],);

  factory Author.fromJson(Map<String, dynamic> json) => _$AuthorFromJson(json);

  Map<String, dynamic> toJson() => _$AuthorToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

