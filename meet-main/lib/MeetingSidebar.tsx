import React, { useState, useRef, useEffect } from 'react';
import { useRoomContext } from '@livekit/components-react';
import { X, FileText, Upload, Copy, FileIcon, Image as ImageIcon, FileVideo } from 'lucide-react';

interface TranscriptItem {
    timestamp: string;
    speaker: string;
    text: string;
}

interface FileItem {
    id: string;
    name: string;
    size: number;
    sender: string;
    url?: string;
    timestamp: string;
    mimeType?: string;
}

interface MeetingSidebarProps {
    transcripts: TranscriptItem[];
    files: FileItem[];
    isOpen: boolean;
    onClose: () => void;
}

// Generate consistent color for each speaker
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

export function MeetingSidebar({ transcripts, files, isOpen, onClose }: MeetingSidebarProps) {
    const [activeTab, setActiveTab] = useState<'transcripts' | 'files'>('transcripts');
    const room = useRoomContext();
    const fileInputRef = useRef<HTMLInputElement>(null);
    const transcriptEndRef = useRef<HTMLDivElement>(null);
    const [uploadProgress, setUploadProgress] = useState<number | null>(null);

    // Auto-scroll to bottom when new transcript arrives
    useEffect(() => {
        if (activeTab === 'transcripts') {
            transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth' });
        }
    }, [transcripts, activeTab]);

    if (!isOpen) return null;

    const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
        const file = event.target.files?.[0];
        if (!file || !room) return;

        try {
            setUploadProgress(0);
            await room.localParticipant.sendFile(file, {
                topic: 'shared-files',
                onProgress: (progress) => {
                    setUploadProgress(Math.round(progress * 100));
                }
            });
            setUploadProgress(null);
        } catch (error) {
            console.error("Error sending file:", error);
            setUploadProgress(null);
            alert("Failed to send file.");
        }
    };

    const copyToClipboard = (text: string) => {
        navigator.clipboard.writeText(text);
    };

    const formatSize = (bytes: number) => {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    };

    const renderFilePreview = (file: FileItem) => {
        if (!file.url || !file.mimeType) return null;

        if (file.mimeType.startsWith('image/')) {
            return (
                <img
                    src={file.url}
                    alt={file.name}
                    style={{
                        width: '100%',
                        maxHeight: '200px',
                        objectFit: 'contain',
                        borderRadius: '8px',
                        marginTop: '8px',
                        backgroundColor: '#000'
                    }}
                />
            );
        }

        if (file.mimeType === 'application/pdf') {
            return (
                <iframe
                    src={file.url}
                    style={{
                        width: '100%',
                        height: '300px',
                        border: 'none',
                        borderRadius: '8px',
                        marginTop: '8px'
                    }}
                    title={file.name}
                />
            );
        }

        if (file.mimeType.startsWith('video/')) {
            return (
                <video
                    src={file.url}
                    controls
                    style={{
                        width: '100%',
                        maxHeight: '200px',
                        borderRadius: '8px',
                        marginTop: '8px'
                    }}
                />
            );
        }

        return null;
    };

    return (
        <div style={{
            position: 'absolute',
            right: 0,
            top: 0,
            bottom: 0,
            width: '340px',
            backgroundColor: '#1a1a1a',
            borderLeft: '1px solid #333',
            display: 'flex',
            flexDirection: 'column',
            zIndex: 50,
            color: 'white',
            fontFamily: 'Inter, sans-serif',
            boxShadow: '-4px 0 15px rgba(0,0,0,0.5)'
        }}>
            {/* Header */}
            <div style={{ padding: '16px', borderBottom: '1px solid #333', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h2 style={{ fontSize: '18px', fontWeight: '600', margin: 0 }}>Meeting Assets</h2>
                <button onClick={onClose} style={{ background: 'none', border: 'none', color: '#999', cursor: 'pointer' }}>
                    <X size={20} />
                </button>
            </div>

            {/* Tabs */}
            <div style={{ display: 'flex', borderBottom: '1px solid #333' }}>
                <button
                    onClick={() => setActiveTab('transcripts')}
                    style={{
                        flex: 1,
                        padding: '12px',
                        background: activeTab === 'transcripts' ? '#252525' : 'transparent',
                        border: 'none',
                        borderBottom: activeTab === 'transcripts' ? '2px solid #00ff00' : 'none',
                        color: activeTab === 'transcripts' ? 'white' : '#888',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '8px'
                    }}
                >
                    <FileText size={16} /> Transcripts
                </button>
                <button
                    onClick={() => setActiveTab('files')}
                    style={{
                        flex: 1,
                        padding: '12px',
                        background: activeTab === 'files' ? '#252525' : 'transparent',
                        border: 'none',
                        borderBottom: activeTab === 'files' ? '2px solid #00ff00' : 'none',
                        color: activeTab === 'files' ? 'white' : '#888',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '8px'
                    }}
                >
                    <FileIcon size={16} /> Files
                </button>
            </div>

            {/* Content */}
            <div style={{
                flex: 1,
                overflowY: 'scroll',
                padding: '16px',
                scrollbarWidth: 'none',
                msOverflowStyle: 'none'
            }} className="hide-scrollbar">
                <style>{`
          .hide-scrollbar::-webkit-scrollbar {
            display: none;
          }
        `}</style>

                {/* TRANSCRIPTS TAB */}
                {activeTab === 'transcripts' && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                        {transcripts.length === 0 && <div style={{ color: '#666', textAlign: 'center', marginTop: '20px' }}>No conversation yet.</div>}
                        {transcripts.map((item, idx) => (
                            <div key={idx} style={{ backgroundColor: '#252525', padding: '10px', borderRadius: '8px' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                                    <span style={{ color: getSpeakerColor(item.speaker), fontSize: '13px', fontWeight: 'bold' }}>{item.speaker}</span>
                                    <span style={{ color: '#666', fontSize: '11px' }}>{item.timestamp}</span>
                                </div>
                                <p style={{ margin: 0, fontSize: '14px', lineHeight: '1.4', color: '#e0e0e0' }}>{item.text}</p>
                                <button
                                    onClick={() => copyToClipboard(item.text)}
                                    style={{ marginTop: '8px', background: 'none', border: 'none', color: '#666', fontSize: '11px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '4px' }}
                                >
                                    <Copy size={10} /> Copy
                                </button>
                            </div>
                        ))}
                        <div ref={transcriptEndRef} />
                    </div>
                )}

                {/* FILES TAB */}
                {activeTab === 'files' && (
                    <div>
                        {/* Upload Area */}
                        <div
                            style={{
                                border: '2px dashed #444',
                                borderRadius: '8px',
                                padding: '20px',
                                textAlign: 'center',
                                marginBottom: '20px',
                                cursor: 'pointer',
                                backgroundColor: '#222'
                            }}
                            onClick={() => fileInputRef.current?.click()}
                        >
                            <Upload size={24} style={{ color: '#888', marginBottom: '8px' }} />
                            <div style={{ color: '#ccc', fontSize: '14px' }}>Click to Upload File</div>
                            <input
                                type="file"
                                ref={fileInputRef}
                                style={{ display: 'none' }}
                                onChange={handleFileUpload}
                            />
                            {uploadProgress !== null && (
                                <div style={{ marginTop: '10px', width: '100%', backgroundColor: '#444', height: '4px', borderRadius: '2px' }}>
                                    <div style={{ width: `${uploadProgress}%`, backgroundColor: '#00ff00', height: '100%' }} />
                                </div>
                            )}
                        </div>

                        {/* File List with Previews */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                            {files.length === 0 && <div style={{ color: '#666', textAlign: 'center' }}>No files shared yet.</div>}
                            {files.map((file) => (
                                <div key={file.id} style={{ backgroundColor: '#252525', padding: '12px', borderRadius: '8px' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                                        <div style={{ backgroundColor: '#333', padding: '8px', borderRadius: '6px' }}>
                                            {file.mimeType?.startsWith('image/') ? <ImageIcon size={20} color="#fff" /> :
                                                file.mimeType?.startsWith('video/') ? <FileVideo size={20} color="#fff" /> :
                                                    <FileIcon size={20} color="#fff" />}
                                        </div>
                                        <div style={{ flex: 1, overflow: 'hidden' }}>
                                            <div style={{ fontWeight: '500', fontSize: '14px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: getSpeakerColor(file.sender) }}>{file.name}</div>
                                            <div style={{ fontSize: '11px', color: '#888' }}>
                                                {formatSize(file.size)} • {file.sender} • {file.timestamp}
                                            </div>
                                        </div>
                                    </div>
                                    {renderFilePreview(file)}
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
