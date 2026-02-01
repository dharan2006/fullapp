import { AccessToken, VideoGrant } from 'livekit-server-sdk';
import { NextRequest, NextResponse } from 'next/server';
import { randomString } from '@/lib/client-utils';

const API_KEY = process.env.LIVEKIT_API_KEY;
const API_SECRET = process.env.LIVEKIT_API_SECRET;
const LIVEKIT_URL = process.env.LIVEKIT_URL;
const PLUGIN_API_KEY = process.env.PLUGIN_API_KEY;

if (!API_KEY || !API_SECRET || !LIVEKIT_URL || !PLUGIN_API_KEY) {
  console.error(
    '[rooms/join] LIVEKIT_API_KEY, LIVEKIT_API_SECRET, LIVEKIT_URL, PLUGIN_API_KEY must be set',
  );
}

function withCors(res: NextResponse) {
  res.headers.set('Access-Control-Allow-Origin', 'http://localhost:5500');
  res.headers.set('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.headers.set('Access-Control-Allow-Headers', 'Content-Type');
  return res;
}

export async function OPTIONS() {
  return withCors(new NextResponse(null, { status: 200 }));
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    // NEW: Accept email field
    const { roomId, participantName, apiKey, email } = body ?? {};

    if (!apiKey || apiKey !== PLUGIN_API_KEY) {
      return withCors(
        NextResponse.json({ error: 'Unauthorized' }, { status: 401 }),
      );
    }

    if (!roomId || !participantName) {
      return withCors(
        NextResponse.json(
          { error: 'Missing roomId or participantName' },
          { status: 400 },
        ),
      );
    }

    if (!API_KEY || !API_SECRET || !LIVEKIT_URL) {
      return withCors(
        NextResponse.json(
          { error: 'Server misconfigured - LiveKit env missing' },
          { status: 500 },
        ),
      );
    }

    // unique identity per join
    const participantId = `${participantName}__${randomString(4)}`;

    // NEW: Build metadata with email
    const metadataObj = {
      email: email || '',  // Store email here
      role: 'guest',
    };

    const at = new AccessToken(API_KEY, API_SECRET, {
      identity: participantId,
      name: participantName,
      metadata: JSON.stringify(metadataObj),  // Convert to JSON string
    });

    const grant: VideoGrant = {
      room: roomId,
      roomJoin: true,
      canPublish: true,
      canPublishData: true,
      canSubscribe: true,
    };

    at.addGrant(grant);
    const token = await at.toJwt();

    return withCors(
      NextResponse.json({
        success: true,
        roomId,
        token,
        serverUrl: LIVEKIT_URL,
        meetingUrl: `${process.env.NEXT_PUBLIC_APP_URL}/custom?liveKitUrl=${encodeURIComponent(
          LIVEKIT_URL,
        )}&token=${encodeURIComponent(token)}`,
        participantId,
      }),
    );
  } catch (error) {
    console.error('[rooms/join] error:', error);
    return withCors(
      NextResponse.json({ error: 'Internal error' }, { status: 500 }),
    );
  }
}
