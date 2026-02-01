import { AccessToken, VideoGrant } from 'livekit-server-sdk';
import { NextRequest, NextResponse } from 'next/server';
import { randomString } from '@/lib/client-utils';

const API_KEY = process.env.LIVEKIT_API_KEY;
const API_SECRET = process.env.LIVEKIT_API_SECRET;
const LIVEKIT_URL = process.env.LIVEKIT_URL;
const PLUGIN_API_KEY = process.env.PLUGIN_API_KEY;

if (!API_KEY || !API_SECRET || !LIVEKIT_URL || !PLUGIN_API_KEY) {
  console.error(
    '[rooms/create] LIVEKIT_API_KEY, LIVEKIT_API_SECRET, LIVEKIT_URL, PLUGIN_API_KEY must be set',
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
    // NEW: Accept role
    const { roomName, participantName, apiKey, metadata, email, role } = body;

    // 1) validate plugin key
    if (apiKey !== PLUGIN_API_KEY) {
      return withCors(
        NextResponse.json(
          { error: 'Unauthorized - Invalid API key' },
          { status: 401 },
        ),
      );
    }

    if (!roomName || !participantName) {
      return withCors(
        NextResponse.json(
          { error: 'Missing roomName or participantName' },
          { status: 400 },
        ),
      );
    }

    if (!LIVEKIT_URL || !API_KEY || !API_SECRET) {
      return withCors(
        NextResponse.json(
          { error: 'Server misconfigured - LiveKit env missing' },
          { status: 500 },
        ),
      );
    }

    // 2) generate unique room + participant IDs
    const roomId = `${roomName}_${Date.now()}_${randomString(6)}`;
    const participantId = `${participantName}__${randomString(4)}`;

    // NEW: Build metadata with email and role
    const userRole = role === 'listener' ? 'listener' : 'host';
    const metadataObj = {
      email: email || '',
      role: userRole,
      customData: metadata || '',
    };

    // 3) create access token
    const at = new AccessToken(API_KEY, API_SECRET, {
      identity: participantId,
      name: participantName,
      metadata: JSON.stringify(metadataObj),
    });

    const canPublish = userRole === 'host';

    const grant: VideoGrant = {
      room: roomId,
      roomJoin: true,
      canPublish: canPublish,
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
        expiresIn: null,
      }),
    );
  } catch (error) {
    console.error('Room creation error:', error);
    return withCors(
      NextResponse.json(
        { error: error instanceof Error ? error.message : 'Internal server error' },
        { status: 500 },
      ),
    );
  }
}
