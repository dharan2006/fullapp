'use client';

import React from 'react';
import { useRoomContext, LayoutContext, useLayoutContext } from '@livekit/components-react';

export const LayoutSwitcher: React.FC = () => {
    // We can try to toggle layout context if available, or just manage local state 
    // passed to a custom layout.
    // For now, let's create a visual toggle that we can hook into.

    const [layout, setLayout] = React.useState<'grid' | 'speaker'>('grid');

    return (
        <div style={{
            position: 'fixed',
            top: '20px',
            right: '20px',
            zIndex: 50,
            display: 'flex',
            gap: '8px',
            background: 'rgba(0,0,0,0.6)',
            padding: '6px',
            borderRadius: '10px',
            backdropFilter: 'blur(10px)',
            border: '1px solid rgba(255,255,255,0.1)'
        }}>
            <button
                onClick={() => setLayout('grid')}
                style={{
                    background: layout === 'grid' ? 'rgba(255,255,255,0.2)' : 'transparent',
                    border: 'none',
                    color: 'white',
                    padding: '8px',
                    borderRadius: '6px',
                    cursor: 'pointer'
                }}
                title="Grid View"
            >
                <svg w="20" h="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect x="3" y="3" width="7" height="7"></rect>
                    <rect x="14" y="3" width="7" height="7"></rect>
                    <rect x="14" y="14" width="7" height="7"></rect>
                    <rect x="3" y="14" width="7" height="7"></rect>
                </svg>
            </button>

            <button
                onClick={() => setLayout('speaker')}
                style={{
                    background: layout === 'speaker' ? 'rgba(255,255,255,0.2)' : 'transparent',
                    border: 'none',
                    color: 'white',
                    padding: '8px',
                    borderRadius: '6px',
                    cursor: 'pointer'
                }}
                title="Speaker View"
            >
                <svg w="20" h="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                    <line x1="12" y1="8" x2="12" y2="16"></line>
                    <line x1="8" y1="12" x2="16" y2="12"></line>
                </svg>
            </button>
        </div>
    );
};
