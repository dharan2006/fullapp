import React, { useState, useEffect, useRef } from "react";
import { useParams, useNavigate, Link, useSearchParams } from "react-router-dom";
import {
    Loader2, Maximize2, Minimize2, AlertTriangle, ArrowLeft, Share2,
    FileDown, Calendar, Users, Sparkles, CheckCircle, Lightbulb,
    GitBranch, Network, Clock, BookOpen, Target, FlaskConical,
    Briefcase, ListTodo, AlertCircle, Beaker, TrendingUp, FileText
} from "lucide-react";

import MindMap from "../components/MindMap";
import KnowledgeGraph from "../components/KnowledgeGraph";
import KanbanBoard from "../components/KanbanBoard";
import ShareDialog from "../components/ShareDialog";
import { useMeetingData } from "../hooks/useMeetingData";
import { exportToPDF } from "../utils/pdfExport";

// Scenario Configuration - Maps scenario to display info
const SCENARIO_CONFIG = {
    meeting: {
        label: "Meeting",
        icon: Users,
        color: "#ff0071",
        stats: [
            { key: "topics", label: "Topics", icon: GitBranch, color: "#6366f1", getValue: (r) => r.time_blocks?.length || 0 },
            { key: "actions", label: "Action Items", icon: CheckCircle, color: "#10b981", getValue: (r) => r.total_actions || 0 },
            { key: "decisions", label: "Decisions", icon: Lightbulb, color: "#ff0071", getValue: (r) => r.total_decisions || 0 },
            { key: "participants", label: "Participants", icon: Users, color: "#f59e0b", getValue: (r) => r.speakers?.length || 0 }
        ]
    },
    study_notes: {
        label: "Study Notes",
        icon: BookOpen,
        color: "#3b82f6",
        stats: [
            { key: "concepts", label: "Concepts", icon: BookOpen, color: "#3b82f6", getValue: (r) => r.scenario_stats?.total_concepts || 0 },
            { key: "definitions", label: "Definitions", icon: FileText, color: "#6366f1", getValue: (r) => r.scenario_stats?.total_definitions || 0 },
            { key: "examples", label: "Examples", icon: Lightbulb, color: "#f59e0b", getValue: (r) => r.scenario_stats?.total_examples || 0 },
            { key: "formulas", label: "Formulas", icon: Beaker, color: "#10b981", getValue: (r) => r.scenario_stats?.total_formulas || 0 }
        ]
    },
    project_plan: {
        label: "Project Plan",
        icon: Target,
        color: "#f59e0b",
        stats: [
            { key: "milestones", label: "Milestones", icon: Target, color: "#f59e0b", getValue: (r) => r.scenario_stats?.total_milestones || 0 },
            { key: "tasks", label: "Tasks", icon: ListTodo, color: "#10b981", getValue: (r) => r.scenario_stats?.total_tasks || 0 },
            { key: "risks", label: "Risks", icon: AlertCircle, color: "#ef4444", getValue: (r) => r.scenario_stats?.total_risks || 0 },
            { key: "topics", label: "Sections", icon: GitBranch, color: "#6366f1", getValue: (r) => r.time_blocks?.length || 0 }
        ]
    },
    research_paper: {
        label: "Research Paper",
        icon: FlaskConical,
        color: "#8b5cf6",
        stats: [
            { key: "hypotheses", label: "Hypotheses", icon: FlaskConical, color: "#8b5cf6", getValue: (r) => r.scenario_stats?.total_hypotheses || 0 },
            { key: "findings", label: "Findings", icon: Lightbulb, color: "#10b981", getValue: (r) => r.scenario_stats?.total_findings || 0 },
            { key: "topics", label: "Sections", icon: GitBranch, color: "#6366f1", getValue: (r) => r.time_blocks?.length || 0 },
            { key: "concepts", label: "Key Concepts", icon: BookOpen, color: "#3b82f6", getValue: (r) => r.scenario_stats?.total_concepts || 0 }
        ]
    },
    business_document: {
        label: "Business Document",
        icon: Briefcase,
        color: "#10b981",
        stats: [
            { key: "objectives", label: "Objectives", icon: Target, color: "#3b82f6", getValue: (r) => r.scenario_stats?.total_objectives || 0 },
            { key: "strategies", label: "Strategies", icon: TrendingUp, color: "#10b981", getValue: (r) => r.scenario_stats?.total_strategies || 0 },
            { key: "recommendations", label: "Actions", icon: CheckCircle, color: "#f59e0b", getValue: (r) => r.scenario_stats?.total_recommendations || 0 },
            { key: "topics", label: "Sections", icon: GitBranch, color: "#6366f1", getValue: (r) => r.time_blocks?.length || 0 }
        ]
    }
};

// Stats Card Component
const StatCard = ({ icon: Icon, label, value, color }) => (
    <div className="card p-4">
        <div className="flex items-center gap-3">
            <div
                className="w-10 h-10 rounded-xl flex items-center justify-center"
                style={{ background: `${color}15` }}
            >
                <Icon size={20} style={{ color }} />
            </div>
            <div>
                <p className="text-2xl font-bold text-neutral-800">{value}</p>
                <p className="text-xs text-neutral-500 uppercase tracking-wide font-medium">{label}</p>
            </div>
        </div>
    </div>
);



// Scenario Badge
const ScenarioBadge = ({ scenario }) => {
    const config = SCENARIO_CONFIG[scenario] || SCENARIO_CONFIG.meeting;
    const Icon = config.icon;

    return (
        <div
            className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold"
            style={{ background: `${config.color}15`, color: config.color }}
        >
            <Icon size={12} />
            {config.label}
        </div>
    );
};

function MeetingReport() {
    const { meetingId } = useParams();
    const navigate = useNavigate();
    const mindMapRef = useRef(null);

    const {
        loading,
        result,
        error,
        shareUrl,
        isGeneratingLink,
        generateShareLink,
        refresh
    } = useMeetingData(meetingId);

    const [showShareModal, setShowShareModal] = useState(false);
    const [isFullscreen, setIsFullscreen] = useState(false);
    const [isExporting, setIsExporting] = useState(false);




    // Polling for processing status
    useEffect(() => {
        if (result?.status === 'processing') {
            const timer = setInterval(() => {
                refresh();
            }, 3000);
            return () => clearInterval(timer);
        }
    }, [result, refresh]);

    const [searchParams] = useSearchParams();
    const viewMode = searchParams.get('view') || 'mindmap';

    // Refresh data when meetingId changes
    useEffect(() => {
        refresh();
    }, [meetingId, refresh]);

    // Fullscreen Logic
    const toggleFullscreen = () => {
        if (!mindMapRef.current) return;
        if (!document.fullscreenElement) {
            mindMapRef.current.requestFullscreen().catch(err => console.error(err));
            setIsFullscreen(true);
        } else {
            document.exitFullscreen();
            setIsFullscreen(false);
        }
    };

    useEffect(() => {
        const handleFsChange = () => setIsFullscreen(!!document.fullscreenElement);
        document.addEventListener('fullscreenchange', handleFsChange);
        return () => document.removeEventListener('fullscreenchange', handleFsChange);
    }, []);

    const handleShareClick = async () => {
        if (shareUrl) {
            setShowShareModal(true);
        } else {
            try {
                await generateShareLink();
                setShowShareModal(true);
            } catch (e) {
                alert("Failed to generate share link");
            }
        }
    };

    const handleExportPDF = async () => {
        setIsExporting(true);
        await exportToPDF(mindMapRef, result?.time_blocks?.[0]?.meeting_metadata, result?.meeting_id);
        setIsExporting(false);
    };

    // Extract metadata and scenario
    const metadata = result?.time_blocks?.[0]?.meeting_metadata || {};
    const roomName = metadata?.room_name || result?.room_id || "Document Analysis";
    const scenario = result?.scenario || 'meeting';
    const scenarioConfig = SCENARIO_CONFIG[scenario] || SCENARIO_CONFIG.meeting;

    // Loading State
    if (loading) return (
        <div className="h-screen animated-gradient flex flex-col items-center justify-center">
            <div className="text-center">
                <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-[#ff0071] to-[#ff4d9d] flex items-center justify-center mx-auto mb-6 shadow-lg">
                    <Loader2 className="w-8 h-8 text-white animate-spin" />
                </div>
                <h2 className="text-xl font-semibold text-neutral-800 mb-2">Loading Analysis...</h2>
                <p className="text-neutral-500">Fetching your document insights</p>
            </div>
        </div>
    );

    // Error State
    if (error) return (
        <div className="h-screen animated-gradient flex flex-col items-center justify-center p-6">
            <div className="card p-10 text-center max-w-md">
                <div className="w-16 h-16 rounded-2xl bg-red-100 flex items-center justify-center mx-auto mb-6">
                    <AlertTriangle className="w-8 h-8 text-red-500" />
                </div>
                <h2 className="text-xl font-bold text-neutral-900 mb-2">Oops! Something went wrong</h2>
                <p className="text-neutral-600 mb-6">{error}</p>
                <button
                    onClick={() => navigate('/')}
                    className="btn-primary"
                >
                    Go Back Home
                </button>
            </div>
        </div>
    );

    // Processing State
    if (result?.status === 'processing') return (
        <div className="h-screen animated-gradient flex flex-col items-center justify-center">
            <div className="text-center max-w-md">
                <div className="relative w-24 h-24 mx-auto mb-8">
                    <div className="absolute inset-0 rounded-full border-4 border-neutral-200"></div>
                    <div className="absolute inset-0 rounded-full border-4 border-[#ff0071] border-t-transparent animate-spin"></div>
                    <div className="absolute inset-4 rounded-full bg-gradient-to-br from-[#ff0071] to-[#ff4d9d] flex items-center justify-center">
                        <Sparkles className="text-white" size={24} />
                    </div>
                </div>
                <h2 className="text-2xl font-bold text-neutral-800 mb-3">Analyzing Your Document</h2>
                <p className="text-neutral-500 mb-6 leading-relaxed">
                    Our AI is extracting insights based on your document type.
                    This usually takes 1-2 minutes.
                </p>
                <div className="inline-flex items-center gap-2 px-4 py-2 bg-neutral-100 rounded-full text-sm text-neutral-500">
                    <Clock size={14} />
                    <span>Auto-refreshing...</span>
                    <span className="font-mono text-neutral-400">ID: {meetingId?.slice(0, 8)}</span>
                </div>
            </div>
        </div>
    );

    return (
        <div className="h-screen bg-neutral-50 flex flex-col overflow-hidden">
            {/* Header */}
            <header className="glass-strong border-b border-white/50 px-6 py-4 flex items-center justify-between sticky top-0 z-50">
                <div className="flex items-center gap-4">
                    <button
                        onClick={() => navigate('/')}
                        className="p-2 hover:bg-neutral-100 rounded-xl text-neutral-500 transition-colors"
                    >
                        <ArrowLeft size={20} />
                    </button>
                    <Link to="/" className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#ff0071] to-[#ff4d9d] flex items-center justify-center">
                            <Sparkles className="text-white" size={14} />
                        </div>
                    </Link>
                    <div className="h-6 w-px bg-neutral-200"></div>
                    <div>
                        <div className="flex items-center gap-3">
                            <h1 className="text-lg font-bold text-neutral-800 leading-tight">
                                {roomName}
                            </h1>
                            <ScenarioBadge scenario={scenario} />
                        </div>
                        <div className="flex items-center gap-4 text-xs text-neutral-500 mt-0.5">
                            {metadata?.date && (
                                <span className="flex items-center gap-1">
                                    <Calendar size={12} />
                                    {metadata.date}
                                </span>
                            )}
                        </div>
                    </div>
                </div>

                <div className="flex items-center gap-3">

                    <button
                        onClick={handleExportPDF}
                        disabled={isExporting}
                        className="btn-secondary flex items-center gap-2 py-2"
                    >
                        {isExporting ? <Loader2 size={16} className="animate-spin" /> : <FileDown size={16} />}
                        <span className="hidden sm:inline">Export</span>
                    </button>

                    <button
                        onClick={handleShareClick}
                        disabled={isGeneratingLink}
                        className="btn-primary flex items-center gap-2 py-2"
                    >
                        {isGeneratingLink ? <Loader2 size={16} className="animate-spin" /> : <Share2 size={16} />}
                        <span className="hidden sm:inline">Share</span>
                    </button>
                </div>
            </header>

            {/* Dynamic Stats Bar based on Scenario */}
            <div className="px-6 py-4 border-b border-neutral-200 bg-white/50">
                <div className="max-w-7xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-4">
                    {scenarioConfig.stats.map((stat) => (
                        <StatCard
                            key={stat.key}
                            icon={stat.icon}
                            label={stat.label}
                            value={stat.getValue(result)}
                            color={stat.color}
                        />
                    ))}
                </div>
            </div>

            {/* Main Content Area */}
            <div className="flex-1 relative">
                <div
                    ref={mindMapRef}
                    className={`absolute inset-0 bg-white transition-all duration-300 ${isFullscreen
                        ? 'fixed inset-0 z-[100]'
                        : 'm-4 md:m-6 rounded-2xl shadow-xl border border-neutral-200 overflow-hidden'
                        }`}
                >
                    {/* Fullscreen Toggle */}
                    <div className="absolute top-4 right-4 z-10 flex flex-col gap-2">
                        <button
                            onClick={toggleFullscreen}
                            className="p-2.5 bg-white/90 backdrop-blur border border-neutral-200 rounded-xl shadow-sm hover:bg-neutral-50 text-neutral-600 transition-colors"
                            title={isFullscreen ? "Exit Fullscreen" : "Enter Fullscreen"}
                        >
                            {isFullscreen ? <Minimize2 size={18} /> : <Maximize2 size={18} />}
                        </button>
                    </div>

                    {/* Visualization Area */}
                    <div className="w-full h-full relative" ref={mindMapRef}>
                        {result ? (
                            <>
                                {viewMode === 'mindmap' && (
                                    <MindMap report={result.report || result} scenario={scenario} />
                                )}
                                {viewMode === 'graph' && (
                                    <KnowledgeGraph
                                        graphData={
                                            result.graph_data ||
                                            result.report?.graph_data ||
                                            result.report?.graph ||
                                            { nodes: [], edges: [] }
                                        }
                                    />
                                )}
                                {viewMode === 'kanban' && (
                                    <KanbanBoard report={result.report || result} scenario={scenario} />
                                )}
                            </>
                        ) : (
                            <div className="flex items-center justify-center h-full text-neutral-400">
                                <div className="text-center">
                                    <Network size={48} className="mx-auto mb-4 opacity-50" />
                                    <p>No data available for visualization</p>
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </div>

            <ShareDialog
                isOpen={showShareModal}
                onClose={() => setShowShareModal(false)}
                shareUrl={shareUrl}
            />
        </div>
    );
}

export default MeetingReport;
