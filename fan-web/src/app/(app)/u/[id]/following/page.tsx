'use client';

import { use } from 'react';

import { FollowList } from '@/components/profile/follow-list';

/** PROF-04, the "Đang theo dõi" tab (11 §11.5). */
export default function Following({ params }: PageProps<'/u/[id]/following'>) {
  const { id } = use(params);
  return <FollowList userId={id} side="following" />;
}
