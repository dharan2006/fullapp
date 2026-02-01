// app/layout.tsx

import '../styles/globals.css';
import '@livekit/components-styles';
import '@livekit/components-styles/prefabs';
import type { Metadata, Viewport } from 'next';
import { Toaster } from 'react-hot-toast';

export const metadata: Metadata = {
  metadataBase: new URL('http://localhost:3000'),
  title: {
    default: 'PiConf Meet | AI powered conference app',
    template: '%s',
  },
  description:
    'PiConf is an AI-powered telemedicine and conferencing app built on LiveKit with live subtitles and reports.',
  twitter: {
    creator: '@piconf', // change or remove if not needed
    site: '@piconf',
    card: 'summary_large_image',
  },
  openGraph: {
    url: 'https://piconf.example.com', // change to your real URL later
    images: [
      {
        url: '/images/image.png', // C:\Users\dhara\Downloads\final\meet-main\public\images\image.png
        width: 2000,
        height: 1000,
        type: 'image/png',
      },
    ],
    siteName: 'PiConf Meet',
  },
  icons: {
    icon: {
      rel: 'icon',
      url: '/images/image.png', // put favicon file in public/piconf-favicon.png
    },
    apple: [
      {
        rel: 'apple-touch-icon',
        url: '/images/image.png',
        sizes: '180x180',
      },
      {
        rel: 'mask-icon',
        url: '/images/image.png',
        color: '#070707',
      },
    ],
  },
};

export const viewport: Viewport = {
  themeColor: '#070707',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body data-lk-theme="default">
        <Toaster />
        {children}
      </body>
    </html>
  );
}
