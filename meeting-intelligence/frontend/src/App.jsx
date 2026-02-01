import React from 'react';
import { Routes, Route, useNavigate, Link } from 'react-router-dom';
import MeetingReport from './pages/MeetingReport';
import {
    Upload, FileText, Loader2, List, Sparkles, ArrowRight
} from 'lucide-react';
import { uploadAndAnalyze, getMeetings } from './services/api';

// ============================================
// Dot Grid Background
// ============================================
const DotGrid = () => (
    <div className="absolute inset-0 pointer-events-none" style={{ zIndex: 0 }}>
        {/* Dot Pattern */}
        <div
            className="absolute inset-0 opacity-[0.4]"
            style={{
                backgroundImage: 'radial-gradient(#cbd5e1 1.5px, transparent 1.5px)',
                backgroundSize: '24px 24px'
            }}
        />
        {/* Soft Radial Gradient Overlay */}
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,transparent_0%,white_100%)]" />
    </div>
);

// ============================================
// Home Page Component
// ============================================
function Home() {
    const [file, setFile] = React.useState(null);
    const [analyzing, setAnalyzing] = React.useState(false);
    const [uploadProgress, setUploadProgress] = React.useState(0);
    const [scenario, setScenario] = React.useState('meeting');
    const [isDragging, setIsDragging] = React.useState(false);
    const [visualization, setVisualization] = React.useState('mindmap');
    const navigate = useNavigate();

    const handleFileChange = (e) => {
        if (e.target.files) {
            setFile(e.target.files[0]);
        }
    };

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = () => {
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);
        if (e.dataTransfer.files[0]) {
            setFile(e.dataTransfer.files[0]);
        }
    };

    const handleUpload = async () => {
        if (!file) return;

        setAnalyzing(true);
        setUploadProgress(0);

        try {
            const response = await uploadAndAnalyze(file, null, scenario, setUploadProgress);
            const docId = response.document_id || response.meeting_id;
            navigate(`/meeting/${docId}?view=${visualization}`);
        } catch (error) {
            console.error("Upload failed", error);
            alert("Analysis failed. Please check if the API server is running.");
        } finally {
            setAnalyzing(false);
        }
    };

    const clearFile = () => {
        setFile(null);
        setUploadProgress(0);
    };

    return (
        <div className="min-h-screen bg-slate-50 relative overflow-hidden font-sans">
            <DotGrid />

            {/* Navigation */}
            <nav className="relative z-50 px-6 py-5">
                <div className="max-w-7xl mx-auto flex items-center justify-between">
                    <div className="flex items-center gap-1 cursor-default select-none">
                        <span className="text-2xl font-bold tracking-tight">
                            <span className="text-[#ff0071]">pi</span>
                            <span className="text-slate-900">one</span>
                        </span>
                    </div>
                </div>
            </nav>

            {/* Main Hero Section */}
            <main className="relative z-10 px-6 pt-12 pb-24 lg:pt-20">
                <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-16 items-center">

                    {/* Left Column: Hero Text */}
                    <div className="space-y-8 max-w-2xl">
                        <h1 className="text-5xl lg:text-7xl font-extrabold text-slate-900 tracking-tight leading-[1.1]">
                            Wire your ideas with <span className="text-[#ff0071]">Intelligence</span>
                        </h1>

                        <p className="text-lg text-slate-600 leading-relaxed max-w-lg">
                            Transform generic documents into interactive knowledge graphs and visual insights.
                            Just drag, drop, and explore your data like never before.
                        </p>


                    </div>

                    {/* Right Column: Upload Card */}
                    <div className="relative lg:pl-10">
                        {/* Card Shadow/Glow Effect */}
                        <div className="absolute inset-0 bg-gradient-to-tr from-pink-200/40 to-purple-200/40 blur-3xl rounded-full -z-10 transform translate-x-10 translate-y-10" />

                        <div className="bg-white/80 backdrop-blur-xl rounded-2xl border border-white/50 shadow-xl p-2">
                            <div className="bg-white rounded-xl border border-slate-100 p-8 shadow-sm">
                                <div className="text-center mb-6">
                                    <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-pink-50 text-[#ff0071] mb-4">
                                        <Upload size={24} />
                                    </div>
                                    <h3 className="text-xl font-bold text-slate-900">Upload Document</h3>
                                    <p className="text-sm text-slate-500 mt-1">PDF, DOCX, or Text (Max 10MB)</p>
                                </div>

                                {/* Drop Zone */}
                                <div
                                    onDragOver={handleDragOver}
                                    onDragLeave={handleDragLeave}
                                    onDrop={handleDrop}
                                    className={`
                                        relative border-2 border-dashed rounded-xl p-8
                                        flex flex-col items-center justify-center text-center
                                        transition-all duration-200 cursor-pointer group
                                        ${isDragging
                                            ? 'border-[#ff0071] bg-pink-50/50'
                                            : 'border-slate-200 hover:border-[#ff0071]/50 hover:bg-slate-50'
                                        }
                                    `}
                                >
                                    <input
                                        type="file"
                                        accept=".txt,.pdf,.docx"
                                        onChange={handleFileChange}
                                        className="absolute inset-0 opacity-0 cursor-pointer"
                                        disabled={analyzing}
                                    />

                                    {file ? (
                                        <div className="w-full">
                                            <div className="flex items-center gap-3 p-3 rounded-lg bg-slate-50 border border-slate-100 text-left">
                                                <div className="p-2 bg-white rounded shadow-sm">
                                                    <FileText size={20} className="text-[#ff0071]" />
                                                </div>
                                                <div className="flex-1 min-w-0">
                                                    <p className="font-medium text-slate-900 truncate text-sm">{file.name}</p>
                                                    <p className="text-xs text-slate-500">{(file.size / 1024).toFixed(0)} KB</p>
                                                </div>
                                                <button
                                                    onClick={(e) => { e.stopPropagation(); clearFile(); }}
                                                    className="p-1 hover:bg-slate-200 rounded text-slate-400 hover:text-slate-600"
                                                >
                                                    ✕
                                                </button>
                                            </div>
                                        </div>
                                    ) : (
                                        <div className="space-y-2">
                                            <p className="font-medium text-slate-700 group-hover:text-[#ff0071] transition-colors">
                                                Click to browse
                                            </p>
                                            <p className="text-xs text-slate-400">
                                                or drag and drop here
                                            </p>
                                        </div>
                                    )}
                                </div>

                                {/* Options */}
                                <div className="mt-6 space-y-4">
                                    {/* Options Container */}
                                    <div className="grid grid-cols-2 gap-4">
                                        {/* Document Type */}
                                        <div>
                                            <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
                                                Document Type
                                            </label>
                                            <select
                                                value={scenario}
                                                onChange={(e) => setScenario(e.target.value)}
                                                className="w-full bg-slate-50 border border-slate-200 text-slate-700 text-sm rounded-lg focus:ring-[#ff0071] focus:border-[#ff0071] block p-2.5 outline-none transition-shadow focus:ring-2"
                                                disabled={analyzing}
                                            >
                                                <option value="meeting">Meeting Transcript</option>
                                                <option value="study_notes">Study Notes</option>
                                                <option value="project_plan">Project Plan</option>
                                                <option value="research_paper">Research Paper</option>
                                                <option value="business_document">Business Document</option>
                                            </select>
                                        </div>

                                        {/* Visualization Style */}
                                        <div>
                                            <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
                                                Visual Style
                                            </label>
                                            <select
                                                value={visualization}
                                                onChange={(e) => setVisualization(e.target.value)}
                                                className="w-full bg-slate-50 border border-slate-200 text-slate-700 text-sm rounded-lg focus:ring-[#ff0071] focus:border-[#ff0071] block p-2.5 outline-none transition-shadow focus:ring-2"
                                                disabled={analyzing}
                                            >
                                                <option value="mindmap">Mind Map (Flow)</option>
                                                <option value="graph">Knowledge Graph</option>
                                                <option value="kanban">Kanban Board</option>
                                            </select>
                                        </div>
                                    </div>

                                    {analyzing && (
                                        <div className="space-y-2">
                                            <div className="h-1.5 bg-slate-100 rounded-full overflow-hidden">
                                                <div
                                                    className="h-full bg-[#ff0071] transition-all duration-300"
                                                    style={{ width: `${uploadProgress}%` }}
                                                />
                                            </div>
                                            <div className="flex justify-between text-xs text-slate-500 font-medium">
                                                <span>{uploadProgress < 100 ? 'Uploading...' : 'Processing...'}</span>
                                                <span>{uploadProgress}%</span>
                                            </div>
                                        </div>
                                    )}

                                    <button
                                        onClick={handleUpload}
                                        disabled={!file || analyzing}
                                        className={`
                                            w-full py-3.5 px-5 rounded-xl flex items-center justify-center gap-2 font-bold text-sm
                                            transition-all duration-200
                                            ${!file || analyzing
                                                ? 'bg-slate-100 text-slate-400 cursor-not-allowed'
                                                : 'bg-[#ff0071] hover:bg-[#d4005d] text-white shadow-lg shadow-pink-500/25 hover:-translate-y-0.5'
                                            }
                                        `}
                                    >
                                        {analyzing ? (
                                            <>
                                                <Loader2 className="animate-spin" size={18} />
                                                Analyzing Document
                                            </>
                                        ) : (
                                            <>
                                                Generate Visuals
                                                <ArrowRight size={18} />
                                            </>
                                        )}
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
}

// ============================================
// Meeting List Page Component
// ============================================
function MeetingList() {
    const [meetings, setMeetings] = React.useState([]);
    const [loading, setLoading] = React.useState(true);
    const [error, setError] = React.useState(null);
    const navigate = useNavigate();

    React.useEffect(() => {
        loadMeetings();
    }, []);

    const loadMeetings = async () => {
        try {
            setLoading(true);
            const data = await getMeetings();
            setMeetings(data);
        } catch (err) {
            console.error('Failed to load meetings:', err);
            setError('Failed to load meetings');
        } finally {
            setLoading(false);
        }
    };

    const getStatusIcon = (status) => {
        switch (status) {
            case 'ready':
            case 'completed':
                return <CheckCircle size={16} className="text-emerald-500" />;
            case 'processing':
                return <Clock size={16} className="text-amber-500 animate-pulse" />;
            default:
                return <AlertCircle size={16} className="text-red-500" />;
        }
    };

    const getStatusBadge = (status) => {
        const styles = {
            'ready': 'bg-emerald-100 text-emerald-700',
            'completed': 'bg-emerald-100 text-emerald-700',
            'processing': 'bg-amber-100 text-amber-700',
            'default': 'bg-red-100 text-red-700'
        };
        const style = styles[status] || styles.default;
        return (
            <span className={`px-2 py-1 rounded-full text-xs font-medium ${style}`}>
                {status || 'Unknown'}
            </span>
        );
    };

    if (loading) {
        return (
            <div className="min-h-screen animated-gradient flex items-center justify-center">
                <BackgroundDecoration />
                <div className="text-center">
                    <Loader2 className="w-12 h-12 text-[#ff0071] animate-spin mx-auto mb-4" />
                    <p className="text-neutral-600 font-medium">Loading meetings...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen animated-gradient relative">
            <BackgroundDecoration />

            {/* Navigation */}
            <nav className="relative z-50 px-6 py-4">
                <div className="max-w-5xl mx-auto flex items-center justify-between">
                    <Link to="/" className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#ff0071] to-[#ff4d9d] flex items-center justify-center shadow-lg">
                            <Sparkles className="text-white" size={20} />
                        </div>
                        <span className="text-xl font-bold text-neutral-800">Pi One</span>
                    </Link>

                    <Link
                        to="/"
                        className="btn-primary flex items-center gap-2"
                    >
                        <Upload size={18} />
                        New Analysis
                    </Link>
                </div>
            </nav>

            {/* Main Content */}
            <main className="relative z-10 px-6 py-8">
                <div className="max-w-5xl mx-auto">
                    <div className="mb-8">
                        <h1 className="text-3xl font-bold text-neutral-800 mb-2">
                            Meeting History
                        </h1>
                        <p className="text-neutral-500">
                            View and access your analyzed documents
                        </p>
                    </div>

                    {error && (
                        <div className="card bg-red-50 border-red-200 p-4 mb-6 text-red-700">
                            {error}
                        </div>
                    )}

                    {meetings.length === 0 ? (
                        <div className="card p-16 text-center">
                            <div className="w-16 h-16 rounded-2xl bg-neutral-100 flex items-center justify-center mx-auto mb-4">
                                <FileText size={32} className="text-neutral-400" />
                            </div>
                            <h3 className="text-xl font-semibold text-neutral-700 mb-2">
                                No meetings analyzed yet
                            </h3>
                            <p className="text-neutral-500 mb-6">
                                Upload your first transcript to get started
                            </p>
                            <Link to="/" className="btn-primary inline-flex items-center gap-2">
                                <Upload size={18} />
                                Upload Transcript
                            </Link>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            {meetings.map((meeting) => (
                                <div
                                    key={meeting.meeting_id}
                                    onClick={() => navigate(`/meeting/${meeting.meeting_id}`)}
                                    className="card p-5 hover:border-[#ff0071]/30 cursor-pointer transition-all group"
                                >
                                    <div className="flex items-center justify-between">
                                        <div className="flex items-center gap-4">
                                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-[#ff0071]/10 to-[#6366f1]/10 flex items-center justify-center">
                                                {getStatusIcon(meeting.status)}
                                            </div>
                                            <div>
                                                <h3 className="font-semibold text-neutral-800 group-hover:text-[#ff0071] transition-colors">
                                                    {meeting.room || 'Untitled Meeting'}
                                                </h3>
                                                <div className="flex items-center gap-3 mt-1">
                                                    <span className="text-sm text-neutral-400">
                                                        {meeting.time || 'Unknown time'}
                                                    </span>
                                                    {getStatusBadge(meeting.status)}
                                                </div>
                                            </div>
                                        </div>

                                        <div className="flex items-center gap-8">
                                            <div className="text-center">
                                                <p className="text-lg font-bold text-[#ff0071]">
                                                    {meeting.total_actions || 0}
                                                </p>
                                                <p className="text-xs text-neutral-400">Actions</p>
                                            </div>
                                            <div className="text-center">
                                                <p className="text-lg font-bold text-[#6366f1]">
                                                    {meeting.total_decisions || 0}
                                                </p>
                                                <p className="text-xs text-neutral-400">Decisions</p>
                                            </div>
                                            <ChevronRight
                                                size={20}
                                                className="text-neutral-300 group-hover:text-[#ff0071] transition-colors"
                                            />
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </main>
        </div>
    );
}

// ============================================
// App Router Component
// ============================================
function App() {
    return (
        <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/meetings" element={<MeetingList />} />
            <Route path="/meeting/:meetingId" element={<MeetingReport />} />
        </Routes>
    );
}

export default App;
