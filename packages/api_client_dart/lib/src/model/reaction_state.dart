//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'reaction_state.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ReactionState {
  /// Returns a new [ReactionState] instance.
  ReactionState({

    required  this.liked,

    required  this.reactionCount,
  });

  @JsonKey(
    
    name: r'liked',
    required: true,
    includeIfNull: false,
  )


  final bool liked;



          // minimum: 0
  @JsonKey(
    
    name: r'reaction_count',
    required: true,
    includeIfNull: false,
  )


  final int reactionCount;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ReactionState &&
      runtimeType == other.runtimeType &&
      equals(
        [
            liked,
            reactionCount,
        ],
        [
            other.liked,
            other.reactionCount,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        liked,
        reactionCount,
    ],);

  factory ReactionState.fromJson(Map<String, dynamic> json) => _$ReactionStateFromJson(json);

  Map<String, dynamic> toJson() => _$ReactionStateToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

