'use client';

import { use } from 'react';

import { FollowList } from '@/components/profile/follow-list';

/** PROF-04, the "Người theo dõi" tab (11 §11.5). */
export default function Followers({ params }: PageProps<'/u/[id]/followers'>) {
  const { id } = use(params);
  return <FollowList userId={id} side="followers" />;
}
