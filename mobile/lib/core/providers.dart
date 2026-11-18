import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../features/auth/data/auth_interceptor.dart';
import '../features/auth/data/token_store.dart';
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

@Riverpod(keepAlive: true)
TokenStore tokenStore(Ref ref) => TokenStore(ref.watch(secureStorageProvider));

/// The client generated from contracts/openapi (packages/api_client_dart, never edited by hand).
@Riverpod(keepAlive: true)
Future<HangmuApi> api(Ref ref) async {
  final config = ref.watch(appConfigProvider);
  final installation = await ref.watch(installationIdProvider.future);
  final tokens = ref.watch(tokenStoreProvider);
  Dio plain() => Dio(
    BaseOptions(
      baseUrl: config.apiOrigin + HangmuApi.basePath,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 15),
    ),
  )..interceptors.add(ClientHeaders(config, installation));
  final auth = HangmuApi(dio: plain(), interceptors: const []).getAuthApi();
  Future<({String access, String refresh})?> refresh(String token) async {
    try {
      final pair = (await auth.refreshSession(
        refreshRequest: RefreshRequest(refreshToken: token),
      )).data!;
      return (access: pair.accessToken, refresh: pair.refreshToken);
    } on DioException {
      return null;
    }
  }

  // The repeat goes through a client without this interceptor: a repeat that fails again must
  // not queue behind the error handler that is waiting for it.
  final dio = plain();
  dio.interceptors.add(AuthInterceptor(tokens, refresh, plain(), onSignedOut: tokens.clear));
  return HangmuApi(dio: dio, interceptors: const []);
}
