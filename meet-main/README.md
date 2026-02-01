# LiveKit Video Conference App

## 🎥 Simple Video Conferencing (No Translation Agent)

This is a clean video conferencing application powered by LiveKit and Next.js.

## 🚀 Quick Start

### Option 1: Automatic Start (Recommended)

```powershell
.\run_all.bat
```

This will start:
1. ✅ LiveKit Server (port 7880)
2. ✅ Next.js Frontend (port 3000)

### Option 2: Manual Start

**Terminal 1: LiveKit Server**
```powershell
.\livekit-server.exe --config livekit.yaml
```

**Terminal 2: Next.js Frontend**
```powershell
pnpm dev
```

## 📱 Usage

1. Open browser to `http://localhost:3000`
2. Enter a room name
3. Enter your name
4. Allow camera and microphone permissions
5. Start video conferencing!

## ✨ Features

- 🎥 HD video conferencing
- 🎤 Audio communication
- 💬 Text chat
- 🖥️ Screen sharing
- 🎛️ Settings (camera, microphone, video quality)
- 🔐 End-to-end encryption support
- 📱 Responsive design

## 🛠️ Tech Stack

- **Frontend**: Next.js 15, React 18, LiveKit Components
- **Backend**: LiveKit Server (Go-based SFU)
- **Real-time**: WebRTC, LiveKit SDK

## 📁 Project Structure

```
meet-main/
├── app/                    # Next.js app directory
│   ├── page.tsx           # Home page
│   └── rooms/             # Meeting room pages
├── lib/                   # Shared components
├── livekit-server.exe     # LiveKit SFU server
├── livekit.yaml           # Server configuration
└── run_all.bat            # Start script
```

## ⚙️ Configuration

### Environment Variables

`.env`:
```env
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secretsecretsecretsecretsecretsecret1234
LIVEKIT_URL=ws://localhost:7880
```

### LiveKit Server

`livekit.yaml`:
```yaml
port: 7880
keys:
  devkey: secretsecretsecretsecretsecretsecret1234
```

## 🔧 Troubleshooting

### Port Already in Use

```powershell
taskkill /F /IM node.exe
taskkill /F /IM livekit-server.exe
```

Then restart with `.\run_all.bat`

### Can't Connect to Room

1. Check LiveKit server is running
2. Check browser console for errors
3. Verify firewall isn't blocking ports 7880 or 3000

## 📄 License

See LICENSE file
