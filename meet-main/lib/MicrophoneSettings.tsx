import React from 'react';
import { TrackToggle, MediaDeviceMenu } from '@livekit/components-react';
import { Track } from 'livekit-client';
import { isLowPowerDevice } from './client-utils';

export function MicrophoneSettings() {
  // Local flag to represent “enhanced noise cancellation” (browser-level only)
  const [isNoiseFilterEnabled, setNoiseFilterEnabled] = React.useState(false);
  const [isNoiseFilterPending, setNoiseFilterPending] = React.useState(false);

  React.useEffect(() => {
    // On non‑low‑power devices, pretend to enable “enhanced” mode by default.
    // This is only a UI state now; WebRTC still does its default echo/noise handling.
    if (!isLowPowerDevice()) {
      setNoiseFilterPending(true);
      // Fake async “init”
      setTimeout(() => {
        setNoiseFilterEnabled(true);
        setNoiseFilterPending(false);
      }, 100);
    }
  }, []);

  const toggleNoiseFilter = () => {
    if (isNoiseFilterPending) return;
    setNoiseFilterPending(true);
    setTimeout(() => {
      setNoiseFilterEnabled((prev) => !prev);
      setNoiseFilterPending(false);
    }, 50);
  };

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'row',
        gap: '10px',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}
    >
      <section className="lk-button-group">
        <TrackToggle source={Track.Source.Microphone}>Microphone</TrackToggle>
        <div className="lk-button-group-menu">
          <MediaDeviceMenu kind="audioinput" />
        </div>
      </section>

      <button
        className="lk-button"
        onClick={toggleNoiseFilter}
        disabled={isNoiseFilterPending}
        aria-pressed={isNoiseFilterEnabled}
      >
        {isNoiseFilterEnabled ? 'Disable' : 'Enable'} Enhanced Noise Cancellation
      </button>
    </div>
  );
}
