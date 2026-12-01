'use client';

import { use } from 'react';

import { PostEditor } from '@/components/community/post-editor';

/** COMM-02, editing a post within comm.edit.window_minutes (12.5, R5). */
export default function Edit({ params }: PageProps<'/post/[id]/edit'>) {
  const { id } = use(params);
  return <PostEditor postId={id} />;
}
