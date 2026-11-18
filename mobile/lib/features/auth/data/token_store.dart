import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// The refresh token lives in secure storage, the access token in memory only (ADR-008).
class TokenStore {
  TokenStore(this._storage);

  static const _refreshKey = 'refresh_token';
  final FlutterSecureStorage _storage;
  String? access;

  Future<String?> refreshToken() => _storage.read(key: _refreshKey);

  Future<void> save({required String access, required String refresh}) async {
    this.access = access;
    await _storage.write(key: _refreshKey, value: refresh);
  }

  Future<void> clear() async {
    access = null;
    await _storage.delete(key: _refreshKey);
  }
}
