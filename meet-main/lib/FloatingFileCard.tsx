import React, { useState, useRef } from 'react';
import Draggable from 'react-draggable';
import { X } from 'lucide-react';

interface ResizableFileCardProps {
    file: {
        id: string;
        name: string;
        url: string;
        mimeType: string;
        sender: string;
        timestamp: string;
    };
    onClose: () => void;
}

export function ResizableFileCard({ file, onClose }: ResizableFileCardProps) {
    const nodeRef = useRef(null);
    const [size, setSize] = useState({ width: 600, height: 500 });
    const [isResizing, setIsResizing] = useState(false);

    const renderPreview = () => {
        if (file.mimeType.startsWith('image/')) {
            return (
                <img
                    src={file.url}
                    alt={file.name}
                    style={{
                        width: '100%',
                        height: '100%',
                        objectFit: 'contain',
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
                        height: '100%',
                        border: 'none'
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
                        height: '100%',
                        objectFit: 'contain'
                    }}
                />
            );
        }

        return (
            <div style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                height: '100%',
                color: '#ccc'
            }}>
                <div style={{ fontSize: '48px', marginBottom: '16px' }}>📄</div>
                <div style={{ fontSize: '14px', marginBottom: '8px' }}>{file.name}</div>
                <a
                    href={file.url}
                    download={file.name}
                    style={{
                        color: '#00ff00',
                        textDecoration: 'none',
                        padding: '8px 16px',
                        border: '1px solid #00ff00',
                        borderRadius: '4px',
                        marginTop: '8px'
                    }}
                >
                    Download File
                </a>
            </div>
        );
    };

    const handleMouseDown = (e: React.MouseEvent, direction: string) => {
        e.preventDefault();
        setIsResizing(true);

        const startX = e.clientX;
        const startY = e.clientY;
        const startWidth = size.width;
        const startHeight = size.height;

        const handleMouseMove = (e: MouseEvent) => {
            let newWidth = startWidth;
            let newHeight = startHeight;

            if (direction.includes('e')) {
                newWidth = Math.max(300, startWidth + (e.clientX - startX));
            }
            if (direction.includes('w')) {
                newWidth = Math.max(300, startWidth - (e.clientX - startX));
            }
            if (direction.includes('s')) {
                newHeight = Math.max(200, startHeight + (e.clientY - startY));
            }
            if (direction.includes('n')) {
                newHeight = Math.max(200, startHeight - (e.clientY - startY));
            }

            setSize({ width: newWidth, height: newHeight });
        };

        const handleMouseUp = () => {
            setIsResizing(false);
            document.removeEventListener('mousemove', handleMouseMove);
            document.removeEventListener('mouseup', handleMouseUp);
        };

        document.addEventListener('mousemove', handleMouseMove);
        document.addEventListener('mouseup', handleMouseUp);
    };

    return (
        <Draggable nodeRef={nodeRef} bounds="parent" handle=".drag-handle" disabled={isResizing}>
            <div
                ref={nodeRef}
                style={{
                    position: 'absolute',
                    top: '80px',
                    right: '80px',
                    width: `${size.width}px`,
                    height: `${size.height}px`,
                    backgroundColor: 'rgba(20, 20, 20, 0.98)',
                    border: '2px solid #00ff00',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    zIndex: 1000,
                    boxShadow: '0 10px 40px rgba(0,0,0,0.7)',
                    overflow: 'hidden'
                }}
            >
                {/* Resize Handles */}
                <div onMouseDown={(e) => handleMouseDown(e, 'se')} style={{ position: 'absolute', bottom: 0, right: 0, width: '20px', height: '20px', cursor: 'se-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 'sw')} style={{ position: 'absolute', bottom: 0, left: 0, width: '20px', height: '20px', cursor: 'sw-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 'ne')} style={{ position: 'absolute', top: 0, right: 0, width: '20px', height: '20px', cursor: 'ne-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 'nw')} style={{ position: 'absolute', top: 0, left: 0, width: '20px', height: '20px', cursor: 'nw-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 'e')} style={{ position: 'absolute', top: 0, right: 0, width: '10px', height: '100%', cursor: 'e-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 'w')} style={{ position: 'absolute', top: 0, left: 0, width: '10px', height: '100%', cursor: 'w-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 's')} style={{ position: 'absolute', bottom: 0, left: 0, width: '100%', height: '10px', cursor: 's-resize', zIndex: 10 }} />
                <div onMouseDown={(e) => handleMouseDown(e, 'n')} style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '10px', cursor: 'n-resize', zIndex: 10 }} />

                {/* Header */}
                <div
                    className="drag-handle"
                    style={{
                        padding: '12px 16px',
                        backgroundColor: '#1a1a1a',
                        borderBottom: '1px solid #333',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        cursor: 'grab',
                        zIndex: 11
                    }}
                >
                    <div style={{ flex: 1, overflow: 'hidden' }}>
                        <div style={{ color: 'white', fontSize: '14px', fontWeight: 'bold', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {file.name}
                        </div>
                        <div style={{ color: '#888', fontSize: '11px', marginTop: '2px' }}>
                            from {file.sender} • {file.timestamp}
                        </div>
                    </div>
                    <button
                        onClick={onClose}
                        style={{ background: 'none', border: 'none', color: '#ff4444', cursor: 'pointer', padding: 0, marginLeft: '12px' }}
                        title="Close"
                    >
                        <X size={20} />
                    </button>
                </div>

                {/* Content */}
                <div style={{ flex: 1, overflow: 'hidden', backgroundColor: '#0a0a0a' }}>
                    {renderPreview()}
                </div>
            </div>
        </Draggable>
    );
}
