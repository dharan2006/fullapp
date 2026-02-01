import { WebhookReceiver } from 'livekit-server-sdk';
import { NextRequest, NextResponse } from 'next/server';

const receiver = new WebhookReceiver(
    process.env.LIVEKIT_API_KEY!,
    process.env.LIVEKIT_API_SECRET!
);

export async function POST(req: NextRequest) {
    try {
        const body = await req.text();
        const authHeader = req.headers.get('authorization') || '';

        // Verify and parse webhook event - AWAIT the promise!
        const event = await receiver.receive(body, authHeader);

        console.log('📨 Webhook received:', event.event);

        // Handle room finished event
        if (event.event === 'room_finished') {
            const roomName = event.room?.name;
            const participants = (event as any).room?.participants || [];

            console.log(`🏁 Room finished: ${roomName}`);
            console.log(`👥 Participants from LiveKit: ${participants.map((p: any) => p.identity).join(', ')}`);

            // 1. Try to get participant emails from our API (Best for when users have already left)
            let participantEmails: string[] = [];
            try {
                const emailResponse = await fetch(`http://localhost:3000/api/participant-emails?roomName=${roomName}`);
                if (emailResponse.ok) {
                    const emailData = await emailResponse.json();
                    const apiEmails = emailData.emails || [];
                    if (apiEmails.length > 0) {
                        participantEmails = apiEmails;
                        console.log(`📧 Retrieved ${participantEmails.length} emails from API: ${participantEmails.join(', ')}`);
                    }
                }
            } catch (error) {
                console.error('Failed to retrieve participant emails from API:', error);
            }

            // 2. Fallback: Extract from metadata in the webhook event (if API failed or returned nothing)
            if (participantEmails.length === 0) {
                participants.forEach((p: any) => {
                    if (p.metadata) {
                        try {
                            const meta = JSON.parse(p.metadata);
                            if (meta.email) {
                                participantEmails.push(meta.email);
                            }
                        } catch (e) {
                            console.error('Failed to parse metadata for participant:', p.identity);
                        }
                    }
                });

                if (participantEmails.length > 0) {
                    console.log(`📧 Fallback: Extracted ${participantEmails.length} emails from webhook metadata`);
                }
            }

            // Trigger transcript processing in meeting-intelligence API
            // NOTE: DISABLED here because the Python Agent now triggers this directly after saving the transcript.
            // This prevents race conditions where the webhook fires before the file is fully written.
            /*
            try {
                const intelligenceApiUrl = process.env.MEETING_INTELLIGENCE_API || 'http://localhost:8000';

                const response = await fetch(`${intelligenceApiUrl}/api/v1/webhooks/process-room`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        room_name: roomName,
                        participant_emails: participantEmails, // Send emails directly
                        participants: participants.map((p: any) => ({
                            identity: p.identity,
                            name: p.name || p.identity,
                            metadata: p.metadata
                        })),
                        ended_at: new Date().toISOString(),
                        duration: (event as any).room?.duration || 0
                    })
                });

                if (response.ok) {
                    console.log('✅ Transcript processing triggered successfully');
                } else {
                    console.error('❌ Failed to trigger transcript processing:', await response.text());
                }
            } catch (error) {
                console.error('❌ Error calling meeting-intelligence API:', error);
            }
            */
        }

        // Handle participant joined event (optional - for tracking)
        if (event.event === 'participant_joined') {
            console.log(`👋 Participant joined: ${event.participant?.identity}`);
        }

        // Handle participant left event (optional - for tracking)
        if (event.event === 'participant_left') {
            console.log(`👋 Participant left: ${event.participant?.identity}`);
        }

        return NextResponse.json({
            received: true,
            event: event.event
        });

    } catch (error) {
        console.error('❌ Webhook processing error:', error);
        return NextResponse.json(
            { error: 'Webhook processing failed' },
            { status: 500 }
        );
    }
}

// Health check endpoint
export async function GET() {
    return NextResponse.json({
        status: 'ok',
        service: 'livekit-webhook-handler'
    });
}
