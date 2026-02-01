import React, { useState, useEffect } from 'react';
import { toast } from 'react-hot-toast';

interface EmailPromptModalProps {
    roomName: string;
    isOpen: boolean;
    onClose: () => void;
    onEmailSubmit: (email: string) => void;
}

export function EmailPromptModal({ roomName, isOpen, onClose, onEmailSubmit }: EmailPromptModalProps) {
    const [email, setEmail] = useState('');
    const [isValid, setIsValid] = useState(true);

    if (!isOpen) return null;

    const validateEmail = (email: string) => {
        return /\S+@\S+\.\S+/.test(email);
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (validateEmail(email)) {
            onEmailSubmit(email);
            toast.success('Email saved for meeting report!');
            onClose();
        } else {
            setIsValid(false);
            toast.error('Please enter a valid email address');
        }
    };

    return (
        <div style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.7)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999,
            backdropFilter: 'blur(5px)'
        }}>
            <div style={{
                backgroundColor: '#1a1a1a',
                padding: '24px',
                borderRadius: '12px',
                width: '400px',
                maxWidth: '90%',
                boxShadow: '0 8px 32px rgba(0, 0, 0, 0.4)',
                border: '1px solid #333'
            }}>
                <h2 style={{ color: '#fff', marginTop: 0, marginBottom: '12px', fontSize: '20px' }}>
                    📧 Get Your Meeting Report
                </h2>
                <p style={{ color: '#aaa', marginBottom: '20px', lineHeight: '1.5' }}>
                    Please enter your email to receive the AI-generated summary, action items, and full transcript after the meeting ends.
                </p>

                <form onSubmit={handleSubmit}>
                    <input
                        type="email"
                        placeholder="your.email@example.com"
                        value={email}
                        onChange={(e) => {
                            setEmail(e.target.value);
                            setIsValid(true);
                        }}
                        style={{
                            width: '100%',
                            padding: '12px',
                            borderRadius: '8px',
                            border: `1px solid ${isValid ? '#444' : '#ef4444'}`,
                            backgroundColor: '#2a2a2a',
                            color: '#fff',
                            marginBottom: '16px',
                            fontSize: '16px',
                            outline: 'none'
                        }}
                        autoFocus
                    />

                    <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end' }}>
                        <button
                            type="button"
                            onClick={onClose}
                            style={{
                                padding: '10px 16px',
                                borderRadius: '8px',
                                border: 'none',
                                backgroundColor: 'transparent',
                                color: '#aaa',
                                cursor: 'pointer',
                                fontSize: '14px'
                            }}
                        >
                            Skip
                        </button>
                        <button
                            type="submit"
                            style={{
                                padding: '10px 24px',
                                borderRadius: '8px',
                                border: 'none',
                                backgroundColor: '#2563eb', // Blue
                                color: '#fff',
                                cursor: 'pointer',
                                fontWeight: 'bold',
                                fontSize: '14px',
                                transition: 'background-color 0.2s'
                            }}
                        >
                            Save Email
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
