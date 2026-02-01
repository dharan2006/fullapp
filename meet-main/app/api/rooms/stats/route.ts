import { NextRequest, NextResponse } from 'next/server';
import { RoomServiceClient } from 'livekit-server-sdk';

const PLUGIN_API_KEY = process.env.PLUGIN_API_KEY;
const LIVEKIT_URL = process.env.LIVEKIT_URL;
const LIVEKIT_API_KEY = process.env.LIVEKIT_API_KEY;
const LIVEKIT_API_SECRET = process.env.LIVEKIT_API_SECRET;

// POST /api/rooms/stats
export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { roomId, apiKey } = body;

    if (apiKey !== PLUGIN_API_KEY) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    if (!roomId) {
      return NextResponse.json(
        { error: 'Missing roomId' },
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

    // 1) find room via listRooms
    const livekitRooms = await roomService.listRooms();
    const roomInfo = livekitRooms.find((r) => r.name === roomId);

    if (!roomInfo) {
      return NextResponse.json(
        { error: 'Room not found in LiveKit', roomId },
        { status: 404 },
      );
    }

    // 2) list participants
    const participants = await (roomService as any).listParticipants(roomId);

    const stats = {
      roomId: roomInfo.name,
      numParticipants: Number(roomInfo.numParticipants ?? 0),
      creationTime: Number(roomInfo.creationTime ?? 0),
      participants: participants.map((p: any) => ({
        identity: p.identity,
        name: p.name,
        joinedAt: Number(p.joinedAt ?? 0),
      })),
    };

    return NextResponse.json({ success: true, stats });
  } catch (error) {
    console.error('Room stats error:', error);
    return NextResponse.json(
      { error: String(error) },
      { status: 500 },
    );
  }
}
