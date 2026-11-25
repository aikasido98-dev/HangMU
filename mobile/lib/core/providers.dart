import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:hangmu_api/hangmu_api.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:uuid/uuid.dart';

import '../features/auth/application/session.dart';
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
TokenStore tokenStore(Ref ref) {
  final tokens = TokenStore(ref.watch(secureStorageProvider));
  ref.onDispose(tokens.dispose);
  return tokens;
}

Dio _plain(AppConfig config, String installation) => Dio(
  BaseOptions(
    baseUrl: config.apiOrigin + HangmuApi.basePath,
    connectTimeout: const Duration(seconds: 10),
    receiveTimeout: const Duration(seconds: 15),
  ),
)..interceptors.add(ClientHeaders(config, installation));

/// Swaps the stored refresh token for a new pair (POST /auth/refresh, AC-AUTH-12).
@Riverpod(keepAlive: true)
Future<Refresh> refresher(Ref ref) async {
  final config = ref.watch(appConfigProvider);
  final installation = await ref.watch(installationIdProvider.future);
  final auth = HangmuApi(dio: _plain(config, installation), interceptors: const []).getAuthApi();
  return (token) async {
    try {
      final body = RefreshRequest(refreshToken: token);
      final pair = (await auth.refreshSession(refreshRequest: body)).data!;
      return (access: pair.accessToken, refresh: pair.refreshToken);
    } on DioException {
      return null;
    }
  };
}

/// The client generated from contracts/openapi (packages/api_client_dart, never edited by hand).
@Riverpod(keepAlive: true)
Future<HangmuApi> api(Ref ref) async {
  final config = ref.watch(appConfigProvider);
  final installation = await ref.watch(installationIdProvider.future);
  final tokens = ref.watch(tokenStoreProvider);
  final refresh = await ref.watch(refresherProvider.future);
  // The repeat goes through a client without this interceptor: a repeat that fails again must
  // not queue behind the error handler that is waiting for it.
  final dio = _plain(config, installation);
  final retry = _plain(config, installation);
  // A revoked session signs out like the button does, so what this account kept on the phone
  // goes too (DEC-065 item 15).
  Future<void> signOut() => ref.read(sessionProvider.notifier).signOut();
  dio.interceptors.add(AuthInterceptor(tokens, refresh, retry, onSignedOut: signOut));
  return HangmuApi(dio: dio, interceptors: const []);
}
