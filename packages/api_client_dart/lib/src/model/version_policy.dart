//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'version_policy.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class VersionPolicy {
  /// Returns a new [VersionPolicy] instance.
  VersionPolicy({

    required  this.minSupported,

    required  this.latest,

    required  this.forceUpdate,
  });

  @JsonKey(
    
    name: r'min_supported',
    required: true,
    includeIfNull: false,
  )


  final String minSupported;



  @JsonKey(
    
    name: r'latest',
    required: true,
    includeIfNull: false,
  )


  final String latest;



  @JsonKey(
    
    name: r'force_update',
    required: true,
    includeIfNull: false,
  )


  final bool forceUpdate;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is VersionPolicy &&
      runtimeType == other.runtimeType &&
      equals(
        [
            minSupported,
            latest,
            forceUpdate,
        ],
        [
            other.minSupported,
            other.latest,
            other.forceUpdate,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        minSupported,
        latest,
        forceUpdate,
    ],);

  factory VersionPolicy.fromJson(Map<String, dynamic> json) => _$VersionPolicyFromJson(json);

  Map<String, dynamic> toJson() => _$VersionPolicyToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

