'use client';

import React from 'react';
import { decodePassphrase } from '@/lib/client-utils';
import { DebugMode } from '@/lib/Debug';
import { KeyboardShortcuts } from '@/lib/KeyboardShortcuts';
import { RecordingIndicator } from '@/lib/RecordingIndicator';
import { SettingsMenu } from '@/lib/SettingsMenu';
import { ConnectionDetails } from '@/lib/types';
import {
  formatChatMessageLinks,
  LocalUserChoices,
  PreJoin,
  RoomContext,
  VideoConference,
} from '@livekit/components-react';
import {
  ExternalE2EEKeyProvider,
  RoomOptions,
  VideoCodec,
  VideoPresets,
  Room,
  DeviceUnsupportedError,
  RoomConnectOptions,
  RoomEvent,
  TrackPublishDefaults,
  VideoCaptureOptions,
} from 'livekit-client';
import { useRouter } from 'next/navigation';
import { useSetupE2EE } from '@/lib/useSetupE2EE';
import { useLowCPUOptimizer } from '@/lib/usePerfomanceOptimiser';
import { toast } from 'react-hot-toast';
import Draggable from 'react-draggable';
import { ResizableFileCard } from '@/lib/FloatingFileCard';
import { FileListPanel } from '@/lib/FileListPanel';
import { ClosedCaption, Upload, FolderOpen } from 'lucide-react';
import { EmailPromptModal } from '@/lib/EmailPromptModal';

const CONN_DETAILS_ENDPOINT =
  process.env.NEXT_PUBLIC_CONN_DETAILS_ENDPOINT ?? '/api/connection-details';
const SHOW_SETTINGS_MENU = process.env.NEXT_PUBLIC_SHOW_SETTINGS_MENU == 'true';

export function PageClientImpl(props: {
  roomName: string;
  region?: string;
  hq: boolean;
  codec: VideoCodec;
}) {
  const [preJoinChoices, setPreJoinChoices] = React.useState<LocalUserChoices | undefined>(
    undefined,
  );
  const preJoinDefaults = React.useMemo(() => {
    return {
      username: '',
      videoEnabled: true,
      audioEnabled: true,
    };
  }, []);
  const [connectionDetails, setConnectionDetails] = React.useState<ConnectionDetails | undefined>(
    undefined,
  );

  const handlePreJoinSubmit = React.useCallback(async (values: LocalUserChoices) => {
    setPreJoinChoices(values);
    try {
      const url = new URL(CONN_DETAILS_ENDPOINT, window.location.origin);
      url.searchParams.append('roomName', props.roomName);
      url.searchParams.append('participantName', values.username);

      // Pass email as metadata when creating the token
      const urlParams = new URLSearchParams(window.location.search);
      const userEmail = urlParams.get('email') || '';
      if (userEmail) {
        url.searchParams.append('metadata', JSON.stringify({ email: userEmail }));
      }

      if (props.region) {
        url.searchParams.append('region', props.region);
      }
      const connectionDetailsResp = await fetch(url.toString());
      if (!connectionDetailsResp.ok) {
        throw new Error('Failed to fetch connection details');
      }
      const connectionDetailsData = await connectionDetailsResp.json();
      setConnectionDetails(connectionDetailsData);
    } catch (e: any) {
      console.error(e);
      toast.error('Could not join room. Please check your connection.');
    }
  }, [props.roomName, props.region]);

  const handlePreJoinError = React.useCallback((e: any) => {
    console.error(e);
    toast.error('Error access media devices. Please check permissions.');
  }, []);

  return (
    <main data-lk-theme="default" style={{ height: '100%' }}>
      {connectionDetails === undefined || preJoinChoices === undefined ? (
        <div style={{ display: 'grid', placeItems: 'center', height: '100%' }}>
          <PreJoin
            defaults={preJoinDefaults}
            onSubmit={handlePreJoinSubmit}
            onError={handlePreJoinError}
          />
        </div>
      ) : (
        <VideoConferenceComponent
          connectionDetails={connectionDetails}
          userChoices={preJoinChoices}
          options={{ codec: props.codec, hq: props.hq }}
          roomName={props.roomName}
        />
      )}
    </main>
  );
}

function VideoConferenceComponent(props: {
  userChoices: LocalUserChoices;
  connectionDetails: ConnectionDetails;
  options: {
    hq: boolean;
    codec: VideoCodec;
  };
  roomName: string;
}) {
  const [subtitles, setSubtitles] = React.useState<{ id: number; text: string; speaker: string; timestamp: string }[]>([]);
  const [showSubtitles, setShowSubtitles] = React.useState(true);
  const [isFileListOpen, setIsFileListOpen] = React.useState(false);
  const [sharedFiles, setSharedFiles] = React.useState<any[]>([]);
  const [openFiles, setOpenFiles] = React.useState<string[]>([]); // Track which files are open
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const keyProvider = React.useMemo(() => new ExternalE2EEKeyProvider(), []);
  const { worker, e2eePassphrase } = useSetupE2EE();
  const e2eeEnabled = !!(e2eePassphrase && worker);

  const [e2eeSetupComplete, setE2eeSetupComplete] = React.useState(false);

  const roomOptions = React.useMemo((): RoomOptions => {
    let videoCodec: VideoCodec | undefined = props.options.codec ? props.options.codec : 'vp9';
    if (e2eeEnabled && (videoCodec === 'av1' || videoCodec === 'vp9')) {
      videoCodec = undefined;
    }
    const videoCaptureDefaults: VideoCaptureOptions = {
      deviceId: props.userChoices.videoDeviceId ?? undefined,
      resolution: props.options.hq ? VideoPresets.h2160 : VideoPresets.h720,
    };
    const publishDefaults: TrackPublishDefaults = {
      dtx: false,
      videoSimulcastLayers: props.options.hq
        ? [VideoPresets.h1080, VideoPresets.h720]
        : [VideoPresets.h540, VideoPresets.h216],
      red: !e2eeEnabled,
      videoCodec,
    };
    return {
      videoCaptureDefaults,
      publishDefaults,
      audioCaptureDefaults: {
        deviceId: props.userChoices.audioDeviceId ?? undefined,
      },
      adaptiveStream: true,
      dynacast: true,
      e2ee: keyProvider && worker && e2eeEnabled ? { keyProvider, worker } : undefined,
      singlePeerConnection: true,
    };
  }, [props.userChoices, props.options.hq, props.options.codec, e2eeEnabled, keyProvider, worker]);

  const room = React.useMemo(() => new Room(roomOptions), [roomOptions]);

  const router = useRouter();
  const handleOnLeave = React.useCallback(() => router.push('/'), [router]);

  const handleError = React.useCallback((error: Error) => {
    console.error(error);
    toast.error(`Error: ${error.message}`);
  }, []);

  const handleEncryptionError = React.useCallback((error: Error) => {
    console.error(error);
    toast.error(`Encryption Error: ${error.message}`);
  }, []);

  const connectOptions = React.useMemo((): RoomConnectOptions => {
    return {
      autoSubscribe: true,
    };
  }, []);

  React.useEffect(() => {
    room.on(RoomEvent.Disconnected, handleOnLeave);
    room.on(RoomEvent.EncryptionError, handleEncryptionError);
    room.on(RoomEvent.MediaDevicesError, handleError);

    if (e2eeSetupComplete) {
      room
        .connect(
          props.connectionDetails.serverUrl,
          props.connectionDetails.participantToken,
          connectOptions,
        )
        .then(async () => {
          // Store participant email in our API
          const urlParams = new URLSearchParams(window.location.search);
          const userEmail = urlParams.get('email') || '';

          if (userEmail) {
            try {
              await fetch('/api/participant-emails', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  action: 'join',
                  roomName: room.name,
                  participantIdentity: room.localParticipant.identity,
                  email: userEmail
                })
              });
              console.log('✅ Stored participant email:', userEmail);
            } catch (error) {
              console.error('Failed to store email:', error);
            }
          }

          // Only enable devices AFTER connection is established
          if (props.userChoices.videoEnabled) {
            return room.localParticipant.setCameraEnabled(true);
          }
        })
        .then(() => {
          if (props.userChoices.audioEnabled) {
            return room.localParticipant.setMicrophoneEnabled(true);
          }
        })
        .catch((error: any) => {
          handleError(error);
        });
    }
    return () => {
      room.off(RoomEvent.Disconnected, handleOnLeave);
      room.off(RoomEvent.EncryptionError, handleEncryptionError);
      room.off(RoomEvent.MediaDevicesError, handleError);
    };
  }, [
    e2eeSetupComplete,
    room,
    props.connectionDetails,
    props.userChoices,
    connectOptions,
    handleOnLeave,
    handleError,
    handleEncryptionError,
  ]);

  // --- Email Prompt Logic ---
  const [showEmailModal, setShowEmailModal] = React.useState(false);

  React.useEffect(() => {
    // Check if email was provided in URL
    const urlParams = new URLSearchParams(window.location.search);
    const userEmail = urlParams.get('email');

    // If connected and no email, show modal (delay slightly to not block initial connection)
    if (room.state === 'connected' && !userEmail) {
      const timer = setTimeout(() => setShowEmailModal(true), 2000);
      return () => clearTimeout(timer);
    }
  }, [room.state]);

  const handleEmailSubmit = async (email: string) => {
    try {
      await fetch('/api/participant-emails', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action: 'join',
          roomName: room.name,
          participantIdentity: room.localParticipant.identity,
          email: email
        })
      });
      console.log('✅ Stored participant email via modal:', email);
    } catch (error) {
      console.error('Failed to store email:', error);
      toast.error('Failed to save email to server');
    }
  };

  // Handle Incoming Subtitles & Files
  React.useEffect(() => {
    if (!room) return;

    const handleData = (payload: Uint8Array, participant: any, kind: any, topic?: string) => {
      if (topic === 'subtitles') {
        const str = new TextDecoder().decode(payload);
        try {
          const data = JSON.parse(str);
          const now = new Date();
          const timestamp = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
          const id = Date.now() + Math.random(); // Unique ID

          const newItem = {
            id,
            text: data.text,
            speaker: data.participantName,
            timestamp
          };

          setSubtitles(prev => {
            // Keep last 3 items to show "continuous flow"
            const newList = [...prev, newItem];
            return newList.slice(-3);
          });

          // Fade out after 6 seconds
          setTimeout(() => {
            setSubtitles(prev => prev.filter(item => item.id !== id));
          }, 6000);

        } catch (e) {
          console.error('Failed to parse subtitle', e);
        }
      }
    };

    room.on(RoomEvent.DataReceived, handleData);

    // Register ByteStream Handler for Files
    room.registerByteStreamHandler('shared-files', async (reader, participantInfo) => {
      const info = reader.info;
      const chunks = await reader.readAll();
      const result = new Blob(chunks as any, { type: info.mimeType });
      const url = URL.createObjectURL(result);
      const now = new Date();
      const timestamp = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

      const newFile = {
        id: info.id,
        name: info.name,
        size: info.size || 0,
        sender: participantInfo.identity,
        url: url,
        timestamp: timestamp,
        mimeType: info.mimeType
      };

      setSharedFiles(prev => [newFile, ...prev]);
      setOpenFiles(prev => [...prev, newFile.id]); // Auto-open new files
      toast.success(`${participantInfo.identity} shared: ${info.name}`);
    });

    return () => {
      room.off(RoomEvent.DataReceived, handleData);
    };
  }, [room]);

  const lowPowerMode = useLowCPUOptimizer(room);

  React.useEffect(() => {
    if (lowPowerMode) {
      toast('Low power mode enabled due to high CPU usage', {
        icon: '⚡',
        style: {
          background: '#333',
          color: '#fff',
        }
      });
    }
  }, [lowPowerMode]);

  React.useEffect(() => {
    if (e2eeEnabled) {
      keyProvider
        .setKey(decodePassphrase(e2eePassphrase))
        .then(() => {
          room.setE2EEEnabled(true).catch((e) => {
            if (e instanceof DeviceUnsupportedError) {
              toast.error(
                `Your browser does not support encrypted meetings. Please update it to the latest version.`,
                { duration: 5000 }
              );
              console.error(e);
            } else {
              throw e;
            }
          });
        })
        .then(() => setE2eeSetupComplete(true));
    } else {
      setE2eeSetupComplete(true);
    }
  }, [e2eeEnabled, room, e2eePassphrase, keyProvider]);

  return (
    <div className="lk-room-container" style={{ height: '100%', position: 'relative' }}>
      <RoomContext.Provider value={room}>
        <KeyboardShortcuts />

        {/* TOP RIGHT BUTTONS */}
        <div style={{
          position: 'absolute',
          top: '20px',
          right: '20px',
          display: 'flex',
          gap: '12px',
          zIndex: 100
        }}>
          <button
            onClick={() => setShowSubtitles(!showSubtitles)}
            style={{
              backgroundColor: showSubtitles ? 'rgba(0, 255, 0, 0.2)' : 'rgba(0,0,0,0.5)',
              border: `1px solid ${showSubtitles ? '#00ff00' : '#444'}`,
              color: showSubtitles ? '#00ff00' : 'white',
              padding: '10px',
              borderRadius: '50%',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              boxShadow: '0 4px 10px rgba(0,0,0,0.3)'
            }}
            title="Toggle Subtitles"
          >
            <ClosedCaption size={20} />
          </button>

          <button
            onClick={() => setIsFileListOpen(true)}
            style={{
              backgroundColor: sharedFiles.length > 0 ? 'rgba(0, 255, 0, 0.1)' : 'rgba(0,0,0,0.5)',
              border: `1px solid ${sharedFiles.length > 0 ? '#00ff00' : '#444'}`,
              color: sharedFiles.length > 0 ? '#00ff00' : 'white',
              padding: '10px',
              borderRadius: '50%',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              boxShadow: '0 4px 10px rgba(0,0,0,0.3)',
              position: 'relative'
            }}
            title="View Shared Files"
          >
            <FolderOpen size={20} />
            {sharedFiles.length > 0 && (
              <div style={{
                position: 'absolute',
                top: '-4px',
                right: '-4px',
                backgroundColor: '#00ff00',
                color: '#000',
                borderRadius: '50%',
                width: '18px',
                height: '18px',
                fontSize: '10px',
                fontWeight: 'bold',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                {sharedFiles.length}
              </div>
            )}
          </button>

          <button
            onClick={() => fileInputRef.current?.click()}
            style={{
              backgroundColor: 'rgba(0,0,0,0.5)',
              border: '1px solid #444',
              color: 'white',
              padding: '10px',
              borderRadius: '50%',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              boxShadow: '0 4px 10px rgba(0,0,0,0.3)'
            }}
            title="Share File"
          >
            <Upload size={20} />
          </button>
          <input
            type="file"
            ref={fileInputRef}
            style={{ display: 'none' }}
            onChange={async (e) => {
              const file = e.target.files?.[0];
              if (!file || !room) return;
              try {
                await room.localParticipant.sendFile(file, { topic: 'shared-files' });
                toast.success(`Sharing ${file.name}...`);
              } catch (error) {
                console.error("Error sending file:", error);
                toast.error("Failed to share file.");
              }
            }}
          />
        </div>

        {/* Standard Video Conference with full controls */}
        <VideoConference
          chatMessageFormatter={formatChatMessageLinks}
          SettingsComponent={SHOW_SETTINGS_MENU ? SettingsMenu : undefined}
        />

        {showSubtitles && subtitles.length > 0 && (
          <SubtitleOverlay subtitles={subtitles} />
        )}

        {/* Floating File Cards */}
        {sharedFiles.filter(f => openFiles.includes(f.id)).map(file => (
          <ResizableFileCard
            key={file.id}
            file={file}
            onClose={() => setOpenFiles(prev => prev.filter(id => id !== file.id))}
          />
        ))}

        {/* File List Panel */}
        <FileListPanel
          files={sharedFiles}
          isOpen={isFileListOpen}
          onClose={() => setIsFileListOpen(false)}
          onFileClick={(fileId) => {
            if (!openFiles.includes(fileId)) {
              setOpenFiles(prev => [...prev, fileId]);
            }
          }}
        />

        <DebugMode />
        <RecordingIndicator />

        <EmailPromptModal
          roomName={props.roomName}
          isOpen={showEmailModal}
          onClose={() => setShowEmailModal(false)}
          onEmailSubmit={handleEmailSubmit}
        />

      </RoomContext.Provider>
    </div>
  );
}

function SubtitleOverlay({ subtitles }: { subtitles: any[] }) {
  const nodeRef = React.useRef(null);

  // Auto-scroll logic (not strictly needed since we limit to 3, but good for safety)
  // Actually, we stack them.

  return (
    <Draggable nodeRef={nodeRef} bounds="parent">
      <div ref={nodeRef} style={{
        position: 'absolute',
        bottom: '120px',
        left: 'calc(50% - 250px)', // Centered start
        width: '500px',
        display: 'flex',
        flexDirection: 'column', // Stack them
        gap: '8px',
        justifyContent: 'flex-end',
        zIndex: 1000,
        cursor: 'grab'
      }}>
        {subtitles.map((subtitle) => (
          <div key={subtitle.id} style={{
            backgroundColor: 'rgba(0, 0, 0, 0.7)', // Slightly more transparent for "YouTube" feel
            color: '#ffffff',
            padding: '8px 16px',
            borderRadius: '4px',
            fontSize: '16px',
            lineHeight: '1.4',
            fontFamily: '"Roboto", "Arial", sans-serif',
            textAlign: 'center', // YouTube captions often center
            width: '100%',
            textShadow: '0 1px 2px rgba(0,0,0,0.8)',
            animation: 'fadeIn 0.3s ease-out',
            backdropFilter: 'blur(2px)'
          }}>
            <span style={{ fontWeight: 'bold', color: '#fbbf24', marginRight: '8px' }}>
              {subtitle.speaker}:
            </span>
            {subtitle.text}
          </div>
        ))}
        <style>{`
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
          }
        `}</style>
      </div>
    </Draggable>
  );
}
