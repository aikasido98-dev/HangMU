import { Activate } from '@/components/auth/activate';

/** ADM-01, the one-time activation link of an invite (19 S9). */
export default async function ActivatePage({ params }: PageProps<'/activate/[token]'>) {
  const { token } = await params;
  return <Activate token={token} />;
}
