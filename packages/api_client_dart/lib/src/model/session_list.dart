//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:hangmu_api/src/model/session_list_data_inner.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'session_list.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SessionList {
  /// Returns a new [SessionList] instance.
  SessionList({

    required  this.data,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<SessionListDataInner> data;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is SessionList &&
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

  factory SessionList.fromJson(Map<String, dynamic> json) => _$SessionListFromJson(json);

  Map<String, dynamic> toJson() => _$SessionListToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

