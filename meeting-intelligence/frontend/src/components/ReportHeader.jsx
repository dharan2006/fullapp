import React from 'react';
import { useNavigate } from "react-router-dom";
import { ArrowLeft, Calendar, Users, FileDown, Share2, Loader2 } from "lucide-react";
import { format } from 'date-fns';

const ReportHeader = ({
    metadata,
    meetingId,
    onExportPDF,
    onShare,
    isGeneratingLink,
    isExporting,
    viewMode,
    onViewChange
}) => {
    const navigate = useNavigate();

    const formatDate = (dateStr) => {
        if (!dateStr) return 'N/A';
        try {
            return format(new Date(dateStr), 'PP p');
        } catch (e) {
            return dateStr;
        }
    };

    const roomName = metadata?.room_name || meetingId || "Meeting Report";
    const participants = metadata?.participants || [];

    return (
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between sticky top-0 z-50 shadow-sm">
            <div className="flex items-center gap-4">
                <button onClick={() => navigate('/')} className="p-2 hover:bg-gray-100 rounded-full text-gray-500 transition-colors">
                    <ArrowLeft size={20} />
                </button>
                <div>
                    <h1 className="text-xl font-bold text-gray-900 leading-tight">
                        {roomName}
                    </h1>
                    <div className="flex items-center gap-4 text-xs text-gray-500 mt-1">
                        <span className="flex items-center gap-1">
                            <Calendar size={12} />
                            {formatDate(metadata?.date)}
                        </span>
                        {participants.length > 0 && (
                            <span className="flex items-center gap-1">
                                <Users size={12} />
                                {participants.length} Participant{participants.length !== 1 ? 's' : ''}
                            </span>
                        )}
                    </div>
                </div>
            </div>

            <div className="flex items-center gap-4">
                {/* View Switcher */}
                <div className="flex p-1 bg-gray-100 rounded-lg border border-gray-200">
                    <button
                        onClick={() => onViewChange('mindmap')}
                        className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all ${viewMode === 'mindmap'
                            ? 'bg-white text-indigo-600 shadow-sm'
                            : 'text-gray-500 hover:text-gray-900'
                            }`}
                    >
                        Flow View
                    </button>
                    <button
                        onClick={() => onViewChange('graph')}
                        className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all ${viewMode === 'graph'
                            ? 'bg-white text-indigo-600 shadow-sm'
                            : 'text-gray-500 hover:text-gray-900'
                            }`}
                    >
                        Graph View
                    </button>
                </div>

                <div className="h-6 w-[1px] bg-gray-200"></div>

                <button
                    onClick={onExportPDF}
                    disabled={isExporting}
                    className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg border border-gray-200 transition-colors disabled:opacity-50"
                >
                    {isExporting ? <Loader2 size={16} className="animate-spin" /> : <FileDown size={16} />}
                    <span className="hidden sm:inline">Export PDF</span>
                </button>

                <button
                    onClick={onShare}
                    disabled={isGeneratingLink}
                    className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 rounded-lg shadow-sm transition-colors disabled:opacity-70"
                >
                    {isGeneratingLink ? <Loader2 size={16} className="animate-spin" /> : <Share2 size={16} />}
                    <span className="hidden sm:inline">Share</span>
                </button>
            </div>
        </header>
    );
};

export default ReportHeader;
