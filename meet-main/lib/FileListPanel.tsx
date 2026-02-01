import React from 'react';
import { X, FileIcon, Image as ImageIcon, FileVideo } from 'lucide-react';

interface FileItem {
    id: string;
    name: string;
    sender: string;
    timestamp: string;
    mimeType?: string;
    size: number;
}

interface FileListPanelProps {
    files: FileItem[];
    isOpen: boolean;
    onClose: () => void;
    onFileClick: (fileId: string) => void;
}

const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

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

export function FileListPanel({ files, isOpen, onClose, onFileClick }: FileListPanelProps) {
    if (!isOpen) return null;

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
                    maxWidth: '600px',
                    maxHeight: '70vh',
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
                        <FileIcon size={24} color="#00ff00" />
                        <h2 style={{ fontSize: '20px', fontWeight: '600', margin: 0, color: 'white' }}>
                            Shared Files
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
                    {files.length === 0 && (
                        <div style={{ color: '#666', textAlign: 'center', marginTop: '40px', fontSize: '14px' }}>
                            No files shared yet.
                        </div>
                    )}

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                        {files.map((file) => (
                            <div
                                key={file.id}
                                onClick={() => {
                                    onFileClick(file.id);
                                    onClose();
                                }}
                                style={{
                                    backgroundColor: '#252525',
                                    padding: '14px',
                                    borderRadius: '8px',
                                    cursor: 'pointer',
                                    transition: 'background-color 0.2s',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '12px',
                                    border: '1px solid transparent'
                                }}
                                onMouseEnter={(e) => {
                                    e.currentTarget.style.backgroundColor = '#2a2a2a';
                                    e.currentTarget.style.borderColor = '#00ff00';
                                }}
                                onMouseLeave={(e) => {
                                    e.currentTarget.style.backgroundColor = '#252525';
                                    e.currentTarget.style.borderColor = 'transparent';
                                }}
                            >
                                <div style={{ backgroundColor: '#333', padding: '10px', borderRadius: '6px' }}>
                                    {file.mimeType?.startsWith('image/') ? <ImageIcon size={24} color="#fff" /> :
                                        file.mimeType?.startsWith('video/') ? <FileVideo size={24} color="#fff" /> :
                                            <FileIcon size={24} color="#fff" />}
                                </div>
                                <div style={{ flex: 1, overflow: 'hidden' }}>
                                    <div style={{
                                        fontWeight: '500',
                                        fontSize: '15px',
                                        whiteSpace: 'nowrap',
                                        overflow: 'hidden',
                                        textOverflow: 'ellipsis',
                                        color: 'white',
                                        marginBottom: '4px'
                                    }}>
                                        {file.name}
                                    </div>
                                    <div style={{ fontSize: '12px', color: '#888' }}>
                                        <span style={{ color: getSpeakerColor(file.sender), fontWeight: 'bold' }}>{file.sender}</span>
                                        {' • '}
                                        {formatSize(file.size)}
                                        {' • '}
                                        {file.timestamp}
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
