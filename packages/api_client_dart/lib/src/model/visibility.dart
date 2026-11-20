//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:json_annotation/json_annotation.dart';

/// `public` mọi người đã đăng nhập, `followers` người đang theo dõi mình, `private` chỉ mình tôi (HM-PROF-101)
enum Visibility {
  @JsonValue(r'public')
  public(r'public'),
  @JsonValue(r'followers')
  followers(r'followers'),
  @JsonValue(r'private')
  private(r'private');

  const Visibility(this.value);

  final String value;

  @override
  String toString() => value;
}
