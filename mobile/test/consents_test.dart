import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/app.dart';
import 'package:hangmu/core/limits.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/auth/application/session.dart';
import 'package:hangmu/features/startup/version_gate.dart';
import 'package:hangmu_api/hangmu_api.dart';

import 'support/limits.dart';

/// The documents in force, the consent log, and GET /me naming the nickname step.
class FakeConsents implements HttpClientAdapter {
  final granted = <String, Map<String, dynamic>>{};

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    if (options.method == 'PUT') {
      granted[options.path.split('/').last] = jsonDecode(options.data as String) as Map<String, dynamic>;
      return ResponseBody.fromString('', 204);
    }
    final body = options.path == '/me'
        ? {
            'id': 'u1',
            'status': 'pending_verification',
            'nickname': null,
            'avatar_preset': null,
            'version': 0,
            'next_step': 'nickname',
          }
        : {
            'data': [
              for (final (type, version) in [('terms', '1.1'), ('community_standards', '1.0'), ('privacy', '1.0')])
                {
                  'doc_type': type,
                  'version': version,
                  'hash': 'h-$type',
                  'effective_at': '2026-10-01T00:00:00.000Z',
                  'content_md': '# $type (giả lập)',
                },
            ],
          };
    return ResponseBody.fromString(
      jsonEncode(body),
      200,
      headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
    );
  }

  @override
  void close({bool force = false}) {}
}

void main() {
  testWidgets('AUTH-09 waits for the three boxes, sends their versions, leaves analytics off', (
    tester,
  ) async {
    FlutterSecureStorage.setMockInitialValues({});
    final fake = FakeConsents();
    final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = fake;
    final container = ProviderContainer(
      overrides: [
        mustUpdateProvider.overrideWith((ref) async => false),
        startupProvider.overrideWith((ref) async {}),
        apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
        limitsProvider.overrideWith((ref) async => testLimits),
      ],
    );
    addTearDown(container.dispose);
    container.read(sessionProvider.notifier).moveTo('consents');
    await tester.pumpWidget(
      UncontrolledProviderScope(container: container, child: const HangMuApp()),
    );
    await tester.pumpAndSettle();
    final next = find.widgetWithText(FilledButton, 'Tiếp tục');
    expect(tester.widget<FilledButton>(next).onPressed, isNull); // nothing is ticked in advance
    for (final type in ['terms', 'community_standards', 'privacy']) {
      await tester.tap(find.byKey(Key('consent_$type')));
    }
    await tester.pumpAndSettle();
    await tester.tap(next);
    await tester.pumpAndSettle();
    expect(fake.granted.keys, ['terms', 'community_standards', 'privacy_notice']);
    expect(fake.granted['terms']!['document_version'], '1.1');
    expect(fake.granted['terms']!['surface'], 'AUTH-09');
    expect(find.text('Chọn nickname'), findsOneWidget); // AUTH-03 comes next
  });
}
