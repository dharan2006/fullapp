import { NextRequest, NextResponse } from 'next/server';
import { RoomServiceClient } from 'livekit-server-sdk';

const PLUGIN_API_KEY = process.env.PLUGIN_API_KEY;
const LIVEKIT_URL = process.env.LIVEKIT_URL;
const LIVEKIT_API_KEY = process.env.LIVEKIT_API_KEY;
const LIVEKIT_API_SECRET = process.env.LIVEKIT_API_SECRET;

// POST /api/rooms/end
export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { roomId, apiKey } = body ?? {};

    if (!apiKey || apiKey !== PLUGIN_API_KEY) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    if (!roomId || typeof roomId !== 'string') {
      return NextResponse.json(
        { error: 'Missing or invalid roomId' },
        { status: 400 },
      );
    }

    if (!LIVEKIT_URL || !LIVEKIT_API_KEY || !LIVEKIT_API_SECRET) {
      return NextResponse.json(
        { error: 'Server misconfigured - LiveKit env missing' },
        { status: 500 },
      );
    }

    const roomService = new RoomServiceClient(
      LIVEKIT_URL.replace(/^ws/, 'http'),
      LIVEKIT_API_KEY,
      LIVEKIT_API_SECRET,
    );

    // LiveKit identifies rooms by `name`, which for you == roomId
    await roomService.deleteRoom(roomId);

    return NextResponse.json({ success: true, roomId });
  } catch (error) {
    console.error('End room error:', error);
    return NextResponse.json(
      { error: 'Internal error' },
      { status: 500 },
    );
  }
}
