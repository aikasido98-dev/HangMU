//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:json_annotation/json_annotation.dart';

/// Lớp rate limit theo bảng spec 03 §3.2.3 (ASM-391)
enum LimitClass {
  @JsonValue(r'auth')
  auth(r'auth'),
  @JsonValue(r'otp')
  otp(r'otp'),
  @JsonValue(r'write')
  write(r'write'),
  @JsonValue(r'soc')
  soc(r'soc'),
  @JsonValue(r'chat')
  chat(r'chat'),
  @JsonValue(r'read')
  read(r'read'),
  @JsonValue(r'search')
  search(r'search'),
  @JsonValue(r'ai')
  ai(r'ai'),
  @JsonValue(r'upload')
  upload(r'upload'),
  @JsonValue(r'rep')
  rep(r'rep'),
  @JsonValue(r'admin')
  admin(r'admin'),
  @JsonValue(r'profile_view')
  profileView(r'profile_view'),
  @JsonValue(r'nickname')
  nickname(r'nickname');

  const LimitClass(this.value);

  final String value;

  @override
  String toString() => value;
}
