import { NextRequest, NextResponse } from 'next/server';
import { RoomServiceClient } from 'livekit-server-sdk';

const PLUGIN_API_KEY = process.env.PLUGIN_API_KEY;
const LIVEKIT_URL = process.env.LIVEKIT_URL;
const LIVEKIT_API_KEY = process.env.LIVEKIT_API_KEY;
const LIVEKIT_API_SECRET = process.env.LIVEKIT_API_SECRET;

export async function GET(request: NextRequest) {
  try {
    const apiKey = request.nextUrl.searchParams.get('apiKey');

    if (apiKey !== PLUGIN_API_KEY) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    const roomService = new RoomServiceClient(
      LIVEKIT_URL!.replace(/^ws/, 'http'),
      LIVEKIT_API_KEY!,
      LIVEKIT_API_SECRET!,
    );

    const livekitRooms = await roomService.listRooms();

    const rooms = livekitRooms.map((r) => ({
      roomId: r.name,
      roomName: r.name,
      participantCount: r.numParticipants ?? 0,
    }));

    return NextResponse.json({
      ok: true,
      count: rooms.length,
      rooms,
    });
  } catch (error) {
    console.error('List rooms error:', error);
    return NextResponse.json(
      { error: String(error) },
      { status: 500 },
    );
  }
}
