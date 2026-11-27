//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:json_annotation/json_annotation.dart';

enum StaffRole {
  @JsonValue(r'super_admin')
  superAdmin(r'super_admin'),
  @JsonValue(r'safety_lead')
  safetyLead(r'safety_lead'),
  @JsonValue(r'moderator')
  moderator(r'moderator'),
  @JsonValue(r'compliance_officer')
  complianceOfficer(r'compliance_officer'),
  @JsonValue(r'content_editor')
  contentEditor(r'content_editor'),
  @JsonValue(r'match_operator')
  matchOperator(r'match_operator'),
  @JsonValue(r'analyst')
  analyst(r'analyst'),
  @JsonValue(r'tech_ops')
  techOps(r'tech_ops');

  const StaffRole(this.value);

  final String value;

  @override
  String toString() => value;
}
