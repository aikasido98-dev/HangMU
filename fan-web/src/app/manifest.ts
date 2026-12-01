import type { MetadataRoute } from 'next';

/** The web app manifest: what the phone needs to install Hang MU to its home screen (ADR-013). */
export default function manifest(): MetadataRoute.Manifest {
  return {
    id: '/',
    name: 'Hang MU',
    short_name: 'Hang MU',
    description: 'Cộng đồng fan bóng đá tại Việt Nam. Không phải ứng dụng chính thức của câu lạc bộ.',
    lang: 'vi',
    start_url: '/',
    scope: '/',
    display: 'standalone',
    orientation: 'portrait',
    background_color: '#ffffff',
    theme_color: '#b01e2f',
    icons: [
      { src: '/icons/icon-192.png', sizes: '192x192', type: 'image/png' },
      { src: '/icons/icon-512.png', sizes: '512x512', type: 'image/png' },
      {
        src: '/icons/icon-maskable-512.png',
        sizes: '512x512',
        type: 'image/png',
        purpose: 'maskable',
      },
    ],
  };
}
