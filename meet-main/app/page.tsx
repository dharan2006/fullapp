'use client';

import { useRouter, useSearchParams } from 'next/navigation';
import React, { Suspense, useState, useEffect } from 'react';
import Image from 'next/image';
import { encodePassphrase, randomString } from '@/lib/client-utils';
import styles from '../styles/Home.module.css';
import { toast } from 'react-hot-toast';

function slugify(value: string) {
  return value
    .trim()
    .toLowerCase()
    .replace(/\s+/g, '-')
    .replace(/[^a-z0-9_-]/g, '');
}

/* ------------ ROOM FORM COMPONENT ------------ */

interface RoomFormProps {
  isCreateMode: boolean;
}

function RoomForm({ isCreateMode }: RoomFormProps) {
  const router = useRouter();
  const [roomName, setRoomName] = useState('');
  const [userName, setUserName] = useState('');
  const [userEmail, setUserEmail] = useState('');
  const [e2ee, setE2ee] = useState(false);
  const [sharedPassphrase, setSharedPassphrase] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  // Initialize passphrase on mount if in create mode
  useEffect(() => {
    if (isCreateMode) {
      setSharedPassphrase(randomString(64));
    } else {
      setSharedPassphrase('');
    }
  }, [isCreateMode]);

  const onSubmit: React.FormEventHandler<HTMLFormElement> = async (event) => {
    event.preventDefault();
    setIsLoading(true);

    try {
      const safeRoomId = slugify(roomName);
      if (!safeRoomId) {
        toast.error('Please enter a valid room name');
        setIsLoading(false);
        return;
      }

      // Validate name
      if (!userName.trim()) {
        toast.error('Please enter your name');
        setIsLoading(false);
        return;
      }

      // Validate email
      if (!userEmail || !userEmail.includes('@')) {
        toast.error('Please enter a valid email address');
        setIsLoading(false);
        return;
      }

      if (e2ee && !sharedPassphrase) {
        toast.error('Please enter a passphrase for E2EE');
        setIsLoading(false);
        return;
      }

      // Simulate a small delay for better UX (optional, but makes "Processing" feel real)
      await new Promise((resolve) => setTimeout(resolve, 500));

      // Store name and email in URL params
      const params = new URLSearchParams({
        name: userName,
        email: userEmail
      });

      if (e2ee) {
        const hash = encodePassphrase(sharedPassphrase);
        router.push(`/rooms/${safeRoomId}?${params.toString()}#${hash}`);
      } else {
        router.push(`/rooms/${safeRoomId}?${params.toString()}`);
      }
    } catch (error) {
      console.error(error);
      toast.error('Failed to process request');
      setIsLoading(false);
    }
  };

  return (
    <form className={styles.tabContent} onSubmit={onSubmit}>
      <h3 style={{ marginTop: 0 }}>{isCreateMode ? 'Create Room' : 'Join Room'}</h3>

      <div className={styles.flexColumn} style={{ marginTop: 0 }}>
        <label>
          Room Name
          <input
            className={styles.roundedInput}
            type="text"
            value={roomName}
            onChange={(e) => setRoomName(e.target.value)}
            placeholder="e.g. Daily Standup"
            required
            autoFocus
          />
        </label>
      </div>

      <div className={styles.flexColumn}>
        <label>
          Your Name
          <input
            className={styles.roundedInput}
            type="text"
            value={userName}
            onChange={(e) => setUserName(e.target.value)}
            placeholder="e.g. John Doe"
            required
          />
        </label>
      </div>

      <div className={styles.flexColumn}>
        <label>
          Your Email
          <input
            className={styles.roundedInput}
            type="email"
            value={userEmail}
            onChange={(e) => setUserEmail(e.target.value)}
            placeholder="e.g. john@company.com"
            required
          />
        </label>
      </div>

      <div className={styles.flexColumn}>
        <div className={styles.flexRow}>
          <input
            id={`use-e2ee-${isCreateMode ? 'create' : 'join'}`}
            type="checkbox"
            checked={e2ee}
            onChange={(ev) => setE2ee(ev.target.checked)}
            style={{ accentColor: '#ff4fa3' }}
          />
          <label htmlFor={`use-e2ee-${isCreateMode ? 'create' : 'join'}`} style={{ cursor: 'pointer' }}>
            Enable end-to-end encryption
          </label>
        </div>

        {e2ee && (
          <div className={styles.flexRow}>
            <div style={{ width: '100%' }}>
              <label htmlFor={`passphrase-${isCreateMode ? 'create' : 'join'}`} style={{ display: 'block', marginBottom: '0.5rem' }}>Passphrase</label>
              <input
                id={`passphrase-${isCreateMode ? 'create' : 'join'}`}
                className={styles.roundedInput}
                type="password"
                value={sharedPassphrase}
                onChange={(ev) => setSharedPassphrase(ev.target.value)}
                placeholder="Top Secret Password"
              />
            </div>
          </div>
        )}
      </div>

      <button
        className={`${styles.fullWidthButton} lk-button`}
        type="submit"
        disabled={isLoading}
      >
        {isLoading ? 'Processing...' : (isCreateMode ? 'Create & Join' : 'Join Now')}
      </button>
    </form>
  );
}

/* ------------ TABS WRAPPER ------------ */

function RoomTabs() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const tabParam = searchParams?.get('tab');
  const [activeTab, setActiveTab] = useState<'create' | 'join'>('create');

  useEffect(() => {
    // Sync local state with URL param on mount/change, defaulting to 'create' if invalid
    if (tabParam === 'join') {
      setActiveTab('join');
    } else {
      setActiveTab('create');
    }
  }, [tabParam]);

  function switchTab(tab: 'create' | 'join') {
    setActiveTab(tab);
    router.replace(`/?tab=${tab}`, { scroll: false });
  }

  return (
    <div className={styles.tabContainer}>
      <div className={styles.tabSelect}>
        <button
          className="lk-button"
          onClick={() => switchTab('create')}
          aria-pressed={activeTab === 'create'}
          data-lk-theme="default"
        >
          Create Room
        </button>
        <button
          className="lk-button"
          onClick={() => switchTab('join')}
          aria-pressed={activeTab === 'join'}
          data-lk-theme="default"
        >
          Join Room
        </button>
      </div>

      <RoomForm isCreateMode={activeTab === 'create'} />
    </div>
  );
}

/* ------------ MAIN PAGE ------------ */

export default function Page() {
  return (
    <>
      <main className={styles.main} data-lk-theme="default">
        <div className={styles.headerContainer}>

          <h1>PiConf</h1>
          <p>
            AI-Enabled Tamil Live Translation • Auto-Email Reports with Key Action Points • 100% Secure Meetings
          </p>
        </div>

        <Suspense fallback={<div style={{ color: '#fff' }}>Loading...</div>}>
          <RoomTabs />
        </Suspense>
      </main>

      <footer
        className={styles.footer}
        data-lk-theme="default"
      >
        PiConf © {new Date().getFullYear()}
      </footer>
    </>
  );
}
