//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';
import 'package:equatable/src/equatable_utils.dart';

part 'session_list_data_inner.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SessionListDataInner {
  /// Returns a new [SessionListDataInner] instance.
  SessionListDataInner({

    required  this.id,

    required  this.platform,

     this.deviceModel,

    required  this.appVersion,

    required  this.createdAt,

    required  this.lastSeenAt,

    required  this.current,
  });

  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'platform',
    required: true,
    includeIfNull: false,
  )


  final SessionListDataInnerPlatformEnum platform;



  @JsonKey(
    
    name: r'device_model',
    required: false,
    includeIfNull: false,
  )


  final String? deviceModel;



  @JsonKey(
    
    name: r'app_version',
    required: true,
    includeIfNull: false,
  )


  final String appVersion;



  @JsonKey(
    
    name: r'created_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime createdAt;



  @JsonKey(
    
    name: r'last_seen_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime lastSeenAt;



  @JsonKey(
    
    name: r'current',
    required: true,
    includeIfNull: false,
  )


  final bool current;




    bool operator ==(Object other) {
      return identical(this, other) ||
      other is SessionListDataInner &&
      runtimeType == other.runtimeType &&
      equals(
        [
            id,
            platform,
            deviceModel,
            appVersion,
            createdAt,
            lastSeenAt,
            current,
        ],
        [
            other.id,
            other.platform,
            other.deviceModel,
            other.appVersion,
            other.createdAt,
            other.lastSeenAt,
            other.current,
        ]
      );
    }


    @override
    int get hashCode => runtimeType.hashCode ^ mapPropsToHashCode([
        id,
        platform,
        deviceModel,
        appVersion,
        createdAt,
        lastSeenAt,
        current,
    ],);

  factory SessionListDataInner.fromJson(Map<String, dynamic> json) => _$SessionListDataInnerFromJson(json);

  Map<String, dynamic> toJson() => _$SessionListDataInnerToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum SessionListDataInnerPlatformEnum {
@JsonValue(r'ios')
ios(r'ios'),
@JsonValue(r'android')
android(r'android');

const SessionListDataInnerPlatformEnum(this.value);

final String value;

@override
String toString() => value;
}


