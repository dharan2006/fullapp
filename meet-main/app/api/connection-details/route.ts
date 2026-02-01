import { randomString } from '@/lib/client-utils';
import { getLiveKitURL } from '@/lib/getLiveKitURL';
import { ConnectionDetails } from '@/lib/types';
import { AccessToken, AccessTokenOptions, VideoGrant } from 'livekit-server-sdk';
import { NextRequest, NextResponse } from 'next/server';

const API_KEY = process.env.LIVEKIT_API_KEY;
const API_SECRET = process.env.LIVEKIT_API_SECRET;
const LIVEKIT_URL = process.env.LIVEKIT_URL || 'ws://localhost:7880';
const COOKIE_KEY = 'random-participant-postfix';

export async function GET(request: NextRequest) {
  if (!API_KEY || !API_SECRET || !LIVEKIT_URL) {
    console.error('SERVER ERROR: LiveKit credentials missing in environment.');
    return NextResponse.json({ error: 'Server Misconfiguration' }, { status: 500 });
  }
  try {
    const url = request.nextUrl;

    const roomName = url.searchParams.get('roomName');
    const participantName = url.searchParams.get('participantName');
    const metadata = url.searchParams.get('metadata') ?? '';
    const region = url.searchParams.get('region');

    if (!roomName) {
      return NextResponse.json(
        { error: 'Missing required query parameter: roomName' },
        { status: 400 },
      );
    }
    if (!participantName) {
      return NextResponse.json(
        { error: 'Missing required query parameter: participantName' },
        { status: 400 },
      );
    }
    if (!LIVEKIT_URL || !API_KEY || !API_SECRET) {
      return NextResponse.json(
        { error: 'Server misconfigured: LiveKit environment variables missing' },
        { status: 500 },
      );
    }

    const livekitServerUrl = region ? getLiveKitURL(LIVEKIT_URL, region) : LIVEKIT_URL;
    if (!livekitServerUrl) {
      return NextResponse.json({ error: 'Invalid region' }, { status: 400 });
    }

    // Keep a short, stable suffix per browser session so the same user
    // keeps a consistent LiveKit identity across reconnects.
    let randomParticipantPostfix = request.cookies.get(COOKIE_KEY)?.value;
    if (!randomParticipantPostfix) {
      randomParticipantPostfix = randomString(4);
    }

    const identity = `${participantName}__${randomParticipantPostfix}`;

    const participantToken = await createParticipantToken(
      {
        identity,
        name: participantName,
        metadata,
      },
      roomName,
    );

    const data: ConnectionDetails = {
      serverUrl: livekitServerUrl,
      roomName,
      participantToken,
      participantName,
    };

    return new NextResponse(JSON.stringify(data), {
      status: 200,
      headers: {
        'Content-Type': 'application/json',
        // Stable identity for the same browser; good for plugin sessions
        'Set-Cookie': `${COOKIE_KEY}=${randomParticipantPostfix}; Path=/; HttpOnly; SameSite=Strict; Secure; Expires=${getCookieExpirationTime()}`,
      },
    });
  } catch (error) {
    console.error('[connection-details] error:', error);
    return NextResponse.json(
      { error: error instanceof Error ? error.message : 'Internal server error' },
      { status: 500 },
    );
  }
}

function createParticipantToken(userInfo: AccessTokenOptions, roomName: string) {
  const at = new AccessToken(API_KEY!, API_SECRET!, userInfo);

  // No ttl -> LiveKit default, effectively unlimited meeting duration for now.

  const grant: VideoGrant = {
    room: roomName,
    roomJoin: true,
    canPublish: true,
    canPublishData: true, // needed for subtitles / plugin data
    canSubscribe: true,
    canUpdateOwnMetadata: true, // Allow participants to set their email metadata
  };

  at.addGrant(grant);
  return at.toJwt();
}

function getCookieExpirationTime(): string {
  const now = new Date();
  const time = now.getTime();
  const expireTime = time + 60 * 120 * 1000; // 2 hours cookie lifetime
  now.setTime(expireTime);
  return now.toUTCString();
}
