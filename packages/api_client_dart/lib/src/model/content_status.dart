//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:json_annotation/json_annotation.dart';

/// Người khác chỉ thấy `published`; các trạng thái còn lại chỉ tác giả thấy, kèm nhãn (HM-COMM-108)
enum ContentStatus {
  @JsonValue(r'pending_moderation')
  pendingModeration(r'pending_moderation'),
  @JsonValue(r'published')
  published(r'published'),
  @JsonValue(r'hidden')
  hidden(r'hidden'),
  @JsonValue(r'removed')
  removed(r'removed'),
  @JsonValue(r'rejected')
  rejected(r'rejected'),
  @JsonValue(r'deleted')
  deleted(r'deleted');

  const ContentStatus(this.value);

  final String value;

  @override
  String toString() => value;
}
