import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/claims.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/community/application/community.dart';
import 'package:hangmu_api/hangmu_api.dart';

import 'support/app_harness.dart';
import 'support/community.dart';

ProviderContainer containerFor(FakeApi api) {
  final dio = Dio(BaseOptions(baseUrl: 'http://api/api/v1'))..httpClientAdapter = api;
  final container = ProviderContainer(
    overrides: [
      apiProvider.overrideWith((ref) async => HangmuApi(dio: dio, interceptors: const [])),
      claimsProvider.overrideWithValue(adult),
      memoryDatabase(),
    ],
  );
  addTearDown(container.dispose);
  return container;
}

void main() {
  test('the feed reads its next page by cursor and adds it after the first', () async {
    final api = FakeApi({
      'GET /feed': (request) => request.queryParameters['cursor'] == 'c2'
          ? page([post('p3')])
          : page([post('p1'), post('p2')], next: 'c2'),
    });
    final container = containerFor(api);
    final feed = feedProvider('latest');
    container.listen(feed, (_, _) {}); // kept while the screen shows it
    expect((await container.read(feed.future)).items.map((p) => p.id), ['p1', 'p2']);
    await container.read(feed.notifier).more();
    final read = container.read(feed).requireValue;
    expect(read.items.map((p) => p.id), ['p1', 'p2', 'p3']);
    expect(read.hasMore, isFalse);
  });

  test('replies come with the comment they hang under (COMM-04)', () async {
    final api = FakeApi({
      'GET /comments/c1/replies': (_) => {
        ...page([comment('r1', 'p1', parent: 'c1')]),
        'parent': comment('c1', 'p1', changes: {'reply_count': 1}),
      },
    });
    final read = await containerFor(api).read(repliesProvider('c1').future);
    expect((read.parent?.id, read.items.single.parentCommentId), ('c1', 'c1'));
  });
}
