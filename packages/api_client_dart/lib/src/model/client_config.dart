//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'client_config.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ClientConfig {
  /// Returns a new [ClientConfig] instance.
  ClientConfig({

    required  this.flags,
  });

      /// Key flag (feature.*, ops.*, …) → bật/tắt đã đánh giá cho môi trường
  @JsonKey(
    
    name: r'flags',
    required: true,
    includeIfNull: false,
  )


  final Map<String, bool> flags;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is ClientConfig &&
      runtimeType == other.runtimeType &&
      equals(
        [
            flags,
        ],
        [
            other.flags,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        flags,
    ],);

  factory ClientConfig.fromJson(Map<String, dynamic> json) => _$ClientConfigFromJson(json);

  Map<String, dynamic> toJson() => _$ClientConfigToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

