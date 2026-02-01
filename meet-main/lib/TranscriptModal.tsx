import React from 'react';
import { X, FileText, Copy } from 'lucide-react';

interface TranscriptItem {
    timestamp: string;
    speaker: string;
    text: string;
}

interface TranscriptModalProps {
    transcripts: TranscriptItem[];
    isOpen: boolean;
    onClose: () => void;
}

const getSpeakerColor = (speaker: string): string => {
    const colors = [
        '#00ff00', '#00d4ff', '#ff00ff', '#ffaa00', '#ff4444',
        '#44ff44', '#4444ff', '#ff44ff', '#ffff44', '#44ffff'
    ];
    let hash = 0;
    for (let i = 0; i < speaker.length; i++) {
        hash = speaker.charCodeAt(i) + ((hash << 5) - hash);
    }
    return colors[Math.abs(hash) % colors.length];
};

export function TranscriptModal({ transcripts, isOpen, onClose }: TranscriptModalProps) {
    if (!isOpen) return null;

    const copyToClipboard = (text: string) => {
        navigator.clipboard.writeText(text);
    };

    return (
        <div
            style={{
                position: 'fixed',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                backgroundColor: 'rgba(0, 0, 0, 0.8)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 2000,
                padding: '20px'
            }}
            onClick={onClose}
        >
            <div
                style={{
                    backgroundColor: '#1a1a1a',
                    borderRadius: '12px',
                    width: '100%',
                    maxWidth: '700px',
                    maxHeight: '80vh',
                    display: 'flex',
                    flexDirection: 'column',
                    border: '1px solid #333',
                    boxShadow: '0 20px 60px rgba(0,0,0,0.9)'
                }}
                onClick={(e) => e.stopPropagation()}
            >
                {/* Header */}
                <div style={{
                    padding: '20px',
                    borderBottom: '1px solid #333',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center'
                }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <FileText size={24} color="#00ff00" />
                        <h2 style={{ fontSize: '20px', fontWeight: '600', margin: 0, color: 'white' }}>
                            Meeting Transcript
                        </h2>
                    </div>
                    <button
                        onClick={onClose}
                        style={{ background: 'none', border: 'none', color: '#999', cursor: 'pointer' }}
                    >
                        <X size={24} />
                    </button>
                </div>

                {/* Content */}
                <div style={{
                    flex: 1,
                    overflowY: 'scroll',
                    padding: '20px',
                    scrollbarWidth: 'thin',
                    scrollbarColor: '#333 #1a1a1a'
                }}>
                    {transcripts.length === 0 && (
                        <div style={{ color: '#666', textAlign: 'center', marginTop: '40px', fontSize: '14px' }}>
                            No conversation yet. Start speaking to see transcripts here.
                        </div>
                    )}

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                        {transcripts.map((item, idx) => (
                            <div key={idx} style={{
                                backgroundColor: '#252525',
                                padding: '14px',
                                borderRadius: '8px',
                                borderLeft: `3px solid ${getSpeakerColor(item.speaker)}`
                            }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                                    <span style={{
                                        color: getSpeakerColor(item.speaker),
                                        fontSize: '13px',
                                        fontWeight: 'bold'
                                    }}>
                                        {item.speaker}
                                    </span>
                                    <span style={{ color: '#666', fontSize: '11px' }}>{item.timestamp}</span>
                                </div>
                                <p style={{
                                    margin: 0,
                                    fontSize: '14px',
                                    lineHeight: '1.6',
                                    color: '#e0e0e0'
                                }}>
                                    {item.text}
                                </p>
                                <button
                                    onClick={() => copyToClipboard(item.text)}
                                    style={{
                                        marginTop: '10px',
                                        background: 'none',
                                        border: 'none',
                                        color: '#666',
                                        fontSize: '11px',
                                        cursor: 'pointer',
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '4px'
                                    }}
                                >
                                    <Copy size={10} /> Copy
                                </button>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
