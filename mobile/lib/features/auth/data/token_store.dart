import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// The refresh token lives in secure storage, the access token in memory only (ADR-008).
/// Listeners hear every change of the access token, so what is read from it follows the account
/// that is signed in.
class TokenStore extends ChangeNotifier {
  TokenStore(this._storage);

  static const _refreshKey = 'refresh_token';
  final FlutterSecureStorage _storage;
  String? _access;

  String? get access => _access;

  set access(String? value) {
    if (value != _access) {
      _access = value;
      notifyListeners();
    }
  }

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
