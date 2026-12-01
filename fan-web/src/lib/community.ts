'use client';

import { listFeed } from '@hangmu/api-client/endpoints/community/community';
import { type QueryClient, useInfiniteQuery, useQuery } from '@tanstack/react-query';

import { ok } from './answer';

export type FeedFilter = 'latest' | 'following';

/** COMM-01: a page of the feed after another, by the server's cursor (HM-API-209). */
export function useFeed(filter: FeedFilter) {
  return useInfiniteQuery({
    queryKey: ['feed', filter],
    initialPageParam: null as string | null,
    queryFn: async ({ pageParam }) =>
      ok(await listFeed({ filter, ...(pageParam ? { cursor: pageParam } : {}) })),
    getNextPageParam: (page) => (page.has_more ? page.next_cursor : null),
  });
}

/** The Home block "Bài mới trong cộng đồng": the first `count` posts (home.highlights.count). */
export function useLatestPosts(count: number | undefined) {
  return useQuery({
    queryKey: ['feed', 'home', count],
    enabled: count !== undefined,
    queryFn: async () => ok(await listFeed({ filter: 'latest', limit: count })),
  });
}

/** After a post is written, edited or deleted: the feeds, the Home block, the posts of a member
 * and my own counts all read again (a lesson of the app review: PROF-01 kept the old count). */
export async function refreshAfterWrite(client: QueryClient): Promise<void> {
  await Promise.all([
    client.invalidateQueries({ queryKey: ['feed'] }),
    client.invalidateQueries({ queryKey: ['member-posts'] }),
    client.invalidateQueries({ queryKey: ['post'] }),
    client.invalidateQueries({ predicate: (query) => String(query.queryKey[0]).endsWith('/me') }),
  ]);
}
