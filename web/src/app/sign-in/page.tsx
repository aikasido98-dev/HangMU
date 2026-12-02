import { SignIn } from '@/components/auth/sign-in';

/** ADM-01 (19.5): `?expired=1` when a session ended (S5). */
export default async function SignInPage({ searchParams }: PageProps<'/sign-in'>) {
  const { expired } = await searchParams;
  return <SignIn expired={expired === '1'} />;
}
