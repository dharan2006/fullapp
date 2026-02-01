'use client';

import React from 'react';
import {
    TrackToggle,
    DisconnectButton,
    StartAudio,
} from '@livekit/components-react';
import { Track } from 'livekit-client';

interface Props {
    onToggleSubtitles: () => void;
    subtitlesEnabled: boolean;
    language: 'en' | 'ta';
    onToggleLanguage: () => void;
    onToggleTranscript: () => void;
    transcriptOpen: boolean;
    onToggleChat: () => void;
    chatOpen: boolean;
}

export const CustomControlBar: React.FC<Props> = ({
    onToggleSubtitles,
    subtitlesEnabled,
    language,
    onToggleLanguage,
    onToggleTranscript,
    transcriptOpen,
    onToggleChat,
    chatOpen
}) => {
    return (
        <div className="lk-control-bar" style={{ display: 'flex', gap: '8px', padding: '10px', background: 'rgba(0,0,0,0.8)', borderRadius: '12px', marginBottom: '20px', border: '1px solid rgba(255,255,255,0.1)' }}>
            {/* Standard LiveKit Controls */}
            <TrackToggle source={Track.Source.Microphone} showIcon={true} />
            <TrackToggle source={Track.Source.Camera} showIcon={true} />
            <TrackToggle source={Track.Source.ScreenShare} showIcon={true} />

            {/* Divider */}
            <div style={{ width: '1px', background: '#333', margin: '0 8px' }} />

            {/* Custom Subtitle Controls */}
            <button
                onClick={onToggleSubtitles}
                className="lk-button"
                style={{
                    background: subtitlesEnabled ? '#333' : 'transparent',
                    color: subtitlesEnabled ? '#fff' : '#888',
                    border: '1px solid #333'
                }}
                title="Toggle Subtitles"
            >
                <span style={{ marginRight: '6px' }}>💬</span>
                {subtitlesEnabled ? 'CC On' : 'CC Off'}
            </button>

            {subtitlesEnabled && (
                <button
                    onClick={onToggleLanguage}
                    className="lk-button"
                    style={{ width: '50px', padding: '0', display: 'grid', placeItems: 'center', border: '1px solid #333' }}
                    title="Switch Language"
                >
                    {language === 'en' ? '🇺🇸' : '🇮🇳'}
                </button>
            )}

            {/* Transcript Toggle */}
            <button
                onClick={onToggleTranscript}
                className="lk-button"
                style={{
                    background: transcriptOpen ? '#333' : 'transparent',
                    border: '1px solid #333'
                }}
                title="Transcript"
            >
                <span style={{ marginRight: '6px' }}>📄</span>
                Transcript
            </button>

            {/* Manual Chat Toggle */}
            <button
                onClick={onToggleChat}
                className="lk-button"
                style={{
                    background: chatOpen ? '#333' : 'transparent',
                    border: '1px solid #333'
                }}
                title="Chat"
            >
                <span style={{ marginRight: '6px' }}>💬</span>
                Chat
            </button>

            {/* Divider */}
            <div style={{ width: '1px', background: '#333', margin: '0 8px' }} />

            {/* Leave */}
            <DisconnectButton>Leave</DisconnectButton>

            <StartAudio label="Start Audio" />
        </div>
    );
};
