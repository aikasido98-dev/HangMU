//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'step_up_done.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StepUpDone {
  /// Returns a new [StepUpDone] instance.
  StepUpDone({

    required  this.lastAuthAt,
  });

  @JsonKey(
    
    name: r'last_auth_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime lastAuthAt;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is StepUpDone &&
      runtimeType == other.runtimeType &&
      equals(
        [
            lastAuthAt,
        ],
        [
            other.lastAuthAt,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        lastAuthAt,
    ],);

  factory StepUpDone.fromJson(Map<String, dynamic> json) => _$StepUpDoneFromJson(json);

  Map<String, dynamic> toJson() => _$StepUpDoneToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

