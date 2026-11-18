import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import 'client_headers.dart';
import 'config.dart';

part 'providers.g.dart';

@Riverpod(keepAlive: true)
AppConfig appConfig(Ref ref) => AppConfig.fromEnvironment;

@Riverpod(keepAlive: true)
FlutterSecureStorage secureStorage(Ref ref) => const FlutterSecureStorage();

/// One id per install, kept in secure storage; it is not personal data (10 §10.6).
@Riverpod(keepAlive: true)
Future<String> installationId(Ref ref) async {
  final storage = ref.watch(secureStorageProvider);
  final known = await storage.read(key: 'installation_id');
  if (known != null) {
    return known;
  }
  final created = const Uuid().v4();
  await storage.write(key: 'installation_id', value: created);
  return created;
}

/// The client generated from contracts/openapi (packages/api_client_dart, never edited by hand).
@Riverpod(keepAlive: true)
Future<HangmuApi> api(Ref ref) async {
  final config = ref.watch(appConfigProvider);
  final installation = await ref.watch(installationIdProvider.future);
  final dio = Dio(
    BaseOptions(
      baseUrl: config.apiOrigin + HangmuApi.basePath,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 15),
    ),
  )..interceptors.add(ClientHeaders(config, installation));
  return HangmuApi(dio: dio, interceptors: const []);
}
