//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:json_annotation/json_annotation.dart';

/// `adults_only` không hiện với người dưới 18 tuổi trừ tác giả (R42)
enum AudienceRestriction {
  @JsonValue(r'all')
  all(r'all'),
  @JsonValue(r'adults_only')
  adultsOnly(r'adults_only');

  const AudienceRestriction(this.value);

  final String value;

  @override
  String toString() => value;
}
