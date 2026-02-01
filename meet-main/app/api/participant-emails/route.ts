import { NextRequest, NextResponse } from 'next/server';
import fs from 'fs/promises';
import path from 'path';

// File path for persistent storage
const DATA_FILE_PATH = path.join(process.cwd(), 'participant_emails.json');

// Helper to read data
async function readData(): Promise<Record<string, string[]>> {
    try {
        const data = await fs.readFile(DATA_FILE_PATH, 'utf-8');
        return JSON.parse(data);
    } catch (error) {
        // If file doesn't exist or error, return empty object
        return {};
    }
}

// Helper to write data
async function writeData(data: Record<string, string[]>) {
    await fs.writeFile(DATA_FILE_PATH, JSON.stringify(data, null, 2));
}

export async function GET(req: NextRequest) {
    try {
        const { searchParams } = new URL(req.url);
        const roomName = searchParams.get('roomName');

        if (!roomName) {
            return NextResponse.json({ error: 'Missing roomName parameter' }, { status: 400 });
        }

        const data = await readData();
        const emails = data[roomName] || [];

        console.log(`📧 GET Retrieved ${emails.length} emails for room ${roomName}: ${emails.join(', ')}`);
        return NextResponse.json({ emails });
    } catch (error) {
        console.error('Error in participant-emails GET:', error);
        return NextResponse.json({ error: 'Internal server error' }, { status: 500 });
    }
}

export async function POST(req: NextRequest) {
    try {
        const body = await req.json();
        const { action, roomName, participantIdentity, email } = body;

        if (action === 'join' && roomName && participantIdentity && email) {
            const data = await readData();

            if (!data[roomName]) {
                data[roomName] = [];
            }

            // Avoid duplicates
            if (!data[roomName].includes(email)) {
                data[roomName].push(email);
                await writeData(data);
            }

            console.log(`✅ POST Stored email for ${participantIdentity} in room ${roomName}: ${email}`);
            return NextResponse.json({ success: true });
        }

        if (action === 'clear' && roomName) {
            const data = await readData();
            if (data[roomName]) {
                delete data[roomName];
                await writeData(data);
                console.log(`🗑️ Cleared emails for room ${roomName}`);
            }
            return NextResponse.json({ success: true });
        }

        return NextResponse.json({ error: 'Invalid action' }, { status: 400 });
    } catch (error) {
        console.error('Error in participant-emails POST:', error);
        return NextResponse.json({ error: 'Internal server error' }, { status: 500 });
    }
}
