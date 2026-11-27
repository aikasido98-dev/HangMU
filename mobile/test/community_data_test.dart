import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hangmu/core/api_failure.dart';
import 'package:hangmu/core/claims.dart';
import 'package:hangmu/core/providers.dart';
import 'package:hangmu/features/community/application/community.dart';
import 'package:hangmu/features/community/application/writing.dart';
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

  test('AC-COMM-01: a text sent again goes with the key it was first sent with', () async {
    var down = true;
    final api = FakeApi({
      'POST /posts': (request) => down ? FakeApi.json(503) : FakeApi.json(201, post('p1')),
    });
    final container = containerFor(api);
    final writing = container.read(writingProvider.notifier);
    await expectLater(writing.publish('Bàn thắng đẹp', const []), throwsA(isA<ApiFailure>()));
    down = false;
    expect((await writing.publish('Bàn thắng đẹp', const [])).id, 'p1');
    final keys = api.requests.map((r) => r.headers['Idempotency-Key']).toList();
    expect(keys.toSet(), hasLength(1));
    expect(await container.read(draftingProvider.notifier).load(postSlot()), isNull);
  });

  test('a text keeps its key until the server answered for good (DEC-066)', () async {
    final container = containerFor(FakeApi({}));
    final drafts = container.read(draftingProvider.notifier);
    final first = await drafts.keyFor('post', 'Bản một');
    await drafts.save('post', 'Bản một sửa');
    expect(await drafts.keyFor('post', 'Bản một sửa'), first); // no final answer yet
    await drafts.settled('post');
    expect(await drafts.load('post'), 'Bản một sửa');
    expect(await drafts.keyFor('post', 'Bản hai'), isNot(first));
    await drafts.sent('post');
    expect(await drafts.load('post'), isNull);
  });

  test('a refusal the server stored frees the key; a lost answer keeps it (DEC-066)', () async {
    var answer = 503;
    final api = FakeApi({
      'POST /posts': (_) => answer == 201
          ? FakeApi.json(201, post('p1'))
          : FakeApi.json(answer, {
              'error': {
                'code': answer == 422 ? 'COMM_CONTENT_BLOCKED' : 'SERVICE_UNAVAILABLE',
                'message': '',
                'request_id': 'q',
                'details': {},
              },
            }),
    });
    final writing = containerFor(api).read(writingProvider.notifier);
    await expectLater(writing.publish('Một', const []), throwsA(isA<ApiFailure>()));
    answer = 422;
    await expectLater(writing.publish('Một sửa', const []), throwsA(isA<ApiFailure>()));
    answer = 201;
    await writing.publish('Hai', const []);
    final keys = [for (final r in api.requests) r.headers['Idempotency-Key']];
    expect(keys[1], keys[0]); // the text changed after a 503: the key stays
    expect(keys[2], isNot(keys[1])); // after a stored 422: a new key
  });

  test('a like goes to the server for posts and comments alike', () async {
    final api = FakeApi({
      'PUT /targets/comment/c1/reaction': (_) => {'liked': true, 'reaction_count': 4},
      'DELETE /targets/post/p1/reaction': (_) => {'liked': false, 'reaction_count': 0},
    });
    final writing = containerFor(api).read(writingProvider.notifier);
    expect((await writing.like('comment', 'c1', liked: true)).reactionCount, 4);
    expect((await writing.like('post', 'p1', liked: false)).liked, isFalse);
  });
}
