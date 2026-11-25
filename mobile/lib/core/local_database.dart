import 'package:drift/drift.dart';
import 'package:drift_flutter/drift_flutter.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

part 'local_database.g.dart';

/// Drafts kept on the device until they are posted (12 §12.10, HM-COMM-109, DEC-065 item 15).
///
/// One row per member and slot: `post`, `edit:<post id>`, `comment:<post id>` or
/// `reply:<comment id>`. The row keeps the Idempotency-Key a text was sent with, and that text, so
/// every resend of the same text reuses the key (AC-COMM-01) and a changed text gets a new one.
class Drafts extends Table {
  TextColumn get userId => text()();
  TextColumn get slot => text()();
  TextColumn get body => text()();
  TextColumn get sentKey => text().nullable()();
  TextColumn get sentBody => text().nullable()();
  DateTimeColumn get updatedAt => dateTime()();

  @override
  Set<Column> get primaryKey => {userId, slot};
}

/// The app's local database (drift, ADR-008). Everything in it belongs to the member who wrote
/// it and goes at sign-out, when a session is revoked or the account changes (DEC-065 item 15).
@DriftDatabase(tables: [Drafts])
class LocalDatabase extends _$LocalDatabase {
  LocalDatabase(super.executor);

  @override
  int get schemaVersion => 1;

  Future<Draft?> draftOf(String userId, String slot) => (select(
    drafts,
  )..where((d) => d.userId.equals(userId) & d.slot.equals(slot))).getSingleOrNull();

  Future<void> keep(DraftsCompanion row) => into(drafts).insertOnConflictUpdate(row);

  Future<void> drop(String userId, String slot) =>
      (delete(drafts)..where((d) => d.userId.equals(userId) & d.slot.equals(slot))).go();

  Future<void> forgetAll() => delete(drafts).go();

  /// When another account signs in on this phone, what the others kept goes.
  Future<void> forgetOthers(String userId) =>
      (delete(drafts)..where((d) => d.userId.equals(userId).not())).go();
}

@Riverpod(keepAlive: true)
LocalDatabase localDatabase(Ref ref) {
  final db = LocalDatabase(driftDatabase(name: 'hangmu_local'));
  ref.onDispose(db.close);
  return db;
}
