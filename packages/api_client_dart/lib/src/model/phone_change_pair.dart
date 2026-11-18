//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'phone_change_pair.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class PhoneChangePair {
  /// Returns a new [PhoneChangePair] instance.
  PhoneChangePair({

    required  this.new_,

    required  this.old,
  });

  @JsonKey(
    
    name: r'new',
    required: true,
    includeIfNull: false,
  )


  final String new_;



  @JsonKey(
    
    name: r'old',
    required: true,
    includeIfNull: false,
  )


  final String old;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is PhoneChangePair &&
      runtimeType == other.runtimeType &&
      equals(
        [
            new_,
            old,
        ],
        [
            other.new_,
            other.old,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        new_,
        old,
    ],);

  factory PhoneChangePair.fromJson(Map<String, dynamic> json) => _$PhoneChangePairFromJson(json);

  Map<String, dynamic> toJson() => _$PhoneChangePairToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

