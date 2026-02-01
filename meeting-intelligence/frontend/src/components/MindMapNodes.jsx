import React, { memo } from 'react';
import { Handle, Position, getBezierPath } from '@xyflow/react';
import { motion } from 'framer-motion';
import {
    Clock, CheckCircle2, Lightbulb, Activity, Zap, Target,
    BookOpen, Beaker, AlertTriangle, TrendingUp, Briefcase,
    ListTodo, FileText, FlaskConical
} from 'lucide-react';

// Brand Colors matching the design system
const COLORS = {
    primary: '#ff0071',
    primaryLight: '#ff4d9d',
    secondary: '#6366f1',
    success: '#10b981',
    warning: '#f59e0b',
    danger: '#ef4444',
    info: '#3b82f6',
    purple: '#8b5cf6',
    neutral: '#64748b'
};

// --- Base Node Wrapper with Animation ---
const AnimatedNode = ({ children, className = "", style = {}, onClick, accentColor }) => (
    <motion.div
        initial={{ opacity: 0, scale: 0.9, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.4, ease: "easeOut" }}
        whileHover={{ y: -4, scale: 1.02, transition: { duration: 0.2 } }}
        className={`bg-white rounded-2xl shadow-[0_8px_30px_rgba(0,0,0,0.08)] border border-neutral-100 ${className}`}
        style={{ ...style, cursor: 'pointer' }}
        onClick={onClick}
    >
        {children}
    </motion.div>
);

// --- 1. Root Node (Document) ---
export const RootNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[280px] overflow-hidden hover:shadow-[0_12px_40px_rgba(255,0,113,0.15)] transition-shadow">
            <div className="flex bg-white">
                {/* Gradient Accent Bar */}
                <div className="w-2 self-stretch bg-gradient-to-b from-[#ff0071] to-[#ff4d9d]" />

                <div className="p-5 flex-1">
                    <div className="flex items-center gap-2 mb-2">
                        <div className="w-6 h-6 rounded-lg bg-gradient-to-br from-[#ff0071] to-[#ff4d9d] flex items-center justify-center">
                            <Activity size={12} color="white" />
                        </div>
                        <span className="text-[10px] font-bold tracking-widest text-neutral-400 uppercase">
                            DOCUMENT
                        </span>
                    </div>
                    <div className="text-lg font-bold text-neutral-800 leading-tight">
                        {data.label}
                    </div>
                </div>
            </div>

            <Handle
                type="source"
                position={Position.Right}
                isConnectable={isConnectable}
                className="!bg-gradient-to-r !from-[#ff0071] !to-[#ff4d9d] !w-3 !h-3 !border-2 !border-white !shadow-md"
            />
        </AnimatedNode>
    );
});

// --- 2. Topic Node (Universal Section) ---
export const TopicNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[300px] border-l-4 border-l-[#6366f1] hover:shadow-[0_12px_40px_rgba(99,102,241,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-3 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#6366f1] to-[#818cf8] flex items-center justify-center shadow-sm">
                        <Target size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-[#6366f1] tracking-wider uppercase">TOPIC</span>
                </div>

                <div className="text-base font-bold text-neutral-800 mb-3 leading-snug">
                    {data.label}
                </div>

                {data.time_range && (
                    <div className="inline-flex items-center gap-2 text-neutral-400 bg-neutral-50 px-3 py-1.5 rounded-full">
                        <Clock size={12} />
                        <span className="text-[11px] font-mono font-medium">{data.time_range}</span>
                    </div>
                )}
            </div>

            <Handle
                type="source"
                position={Position.Right}
                isConnectable={isConnectable}
                className="!bg-gradient-to-r !from-[#6366f1] !to-[#818cf8] !w-3 !h-3 !border-2 !border-white !shadow-md"
            />
        </AnimatedNode>
    );
});

// --- 3. Action Node (Meeting) ---
export const ActionNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[260px] hover:shadow-[0_12px_40px_rgba(16,185,129,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-500 to-emerald-400 flex items-center justify-center shadow-sm">
                        <CheckCircle2 size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-emerald-600 uppercase tracking-wide">Action Item</span>
                </div>

                <div className="text-sm font-semibold text-neutral-700 mb-4 leading-relaxed">
                    {data.label}
                </div>

                <div className="flex items-center justify-between pt-3 border-t border-neutral-100">
                    <span className="text-[10px] text-neutral-400 font-medium uppercase tracking-wider">Assigned</span>
                    <span className="px-3 py-1 bg-emerald-50 text-emerald-600 rounded-full text-xs font-semibold">
                        {data.assigned_to || "Unassigned"}
                    </span>
                </div>
            </div>
        </AnimatedNode>
    );
});

// --- 4. Decision Node (Meeting) ---
export const DecisionNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[260px] bg-gradient-to-br from-pink-50 to-rose-50 border border-[#ff0071]/20 hover:shadow-[0_12px_40px_rgba(255,0,113,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#ff0071] to-[#ff4d9d] flex items-center justify-center shadow-sm">
                        <Zap size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-[#ff0071] uppercase tracking-wide">Decision</span>
                </div>

                <div className="text-sm font-bold text-neutral-800 mb-3 leading-relaxed">
                    {data.label}
                </div>

                {data.rationale && (
                    <div className="text-xs text-neutral-500 italic leading-relaxed pl-3 border-l-2 border-[#ff0071]/30 bg-white/50 py-2 rounded-r-lg">
                        "{data.rationale}"
                    </div>
                )}
            </div>
        </AnimatedNode>
    );
});

// --- 5. Insight Node (Key Points) ---
export const InsightNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[240px] bg-gradient-to-br from-amber-50 to-orange-50 border border-amber-200/50 hover:shadow-[0_12px_40px_rgba(245,158,11,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-4">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-amber-500 to-orange-400 flex items-center justify-center shadow-sm">
                        <Lightbulb size={14} color="white" />
                    </div>
                    <span className="text-[10px] font-bold text-amber-600 uppercase tracking-widest">Key Insights</span>
                </div>

                <ul className="space-y-2">
                    {data.insights && data.insights.map((insight, idx) => (
                        <li key={idx} className="flex gap-2 text-xs text-neutral-600 leading-relaxed">
                            <span className="text-amber-500 mt-0.5">→</span>
                            <span>{insight}</span>
                        </li>
                    ))}
                </ul>
            </div>
        </AnimatedNode>
    );
});

// --- 6. Concept Node (Study Notes) ---
export const ConceptNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[280px] bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-200/50 hover:shadow-[0_12px_40px_rgba(59,130,246,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center shadow-sm">
                        <BookOpen size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-blue-600 uppercase tracking-wide">Concept</span>
                </div>

                <div className="text-sm font-bold text-neutral-800 mb-3 leading-relaxed">
                    {data.label || data.name}
                </div>

                {data.definition && (
                    <div className="text-xs text-neutral-600 leading-relaxed bg-white/70 p-3 rounded-lg border border-blue-100">
                        {data.definition}
                    </div>
                )}

                {data.category && (
                    <div className="mt-3 inline-flex items-center gap-1 px-2 py-1 bg-blue-100 text-blue-600 rounded text-[10px] font-medium">
                        {data.category}
                    </div>
                )}
            </div>
        </AnimatedNode>
    );
});

// --- 7. Task Node (Project Plan) ---
export const TaskNode = memo(({ data, isConnectable }) => {
    const priorityColors = {
        high: { bg: 'bg-red-100', text: 'text-red-600', border: 'border-red-200' },
        medium: { bg: 'bg-amber-100', text: 'text-amber-600', border: 'border-amber-200' },
        low: { bg: 'bg-green-100', text: 'text-green-600', border: 'border-green-200' }
    };
    const priority = data.priority?.toLowerCase() || 'medium';
    const colors = priorityColors[priority] || priorityColors.medium;

    return (
        <AnimatedNode className="min-w-[260px] hover:shadow-[0_12px_40px_rgba(249,115,22,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-orange-500 to-orange-400 flex items-center justify-center shadow-sm">
                            <ListTodo size={16} color="white" />
                        </div>
                        <span className="text-xs font-bold text-orange-600 uppercase tracking-wide">Task</span>
                    </div>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${colors.bg} ${colors.text}`}>
                        {priority}
                    </span>
                </div>

                <div className="text-sm font-semibold text-neutral-700 mb-3 leading-relaxed">
                    {data.label || data.task}
                </div>

                <div className="flex items-center justify-between pt-3 border-t border-neutral-100 text-xs">
                    <div className="text-neutral-400">
                        <span className="font-medium">Owner:</span> {data.owner || "TBD"}
                    </div>
                    {data.deadline && (
                        <div className="text-neutral-500 flex items-center gap-1">
                            <Clock size={10} />
                            {data.deadline}
                        </div>
                    )}
                </div>
            </div>
        </AnimatedNode>
    );
});

// --- 8. Milestone Node (Project Plan) ---
export const MilestoneNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[260px] bg-gradient-to-br from-amber-50 to-yellow-50 border border-amber-200/50 hover:shadow-[0_12px_40px_rgba(245,158,11,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-500 to-yellow-500 flex items-center justify-center shadow-sm">
                        <Target size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-amber-600 uppercase tracking-wide">Milestone</span>
                </div>

                <div className="text-sm font-bold text-neutral-800 mb-3 leading-relaxed">
                    {data.label || data.name}
                </div>

                {data.target_date && (
                    <div className="inline-flex items-center gap-2 text-amber-600 bg-amber-100 px-3 py-1.5 rounded-full text-xs font-medium">
                        <Clock size={12} />
                        {data.target_date}
                    </div>
                )}
            </div>

            <Handle
                type="source"
                position={Position.Right}
                isConnectable={isConnectable}
                className="!bg-gradient-to-r !from-amber-500 !to-yellow-500 !w-3 !h-3 !border-2 !border-white !shadow-md"
            />
        </AnimatedNode>
    );
});

// --- 9. Risk Node (Project Plan) ---
export const RiskNode = memo(({ data, isConnectable }) => {
    const impactColors = {
        high: { bg: 'bg-red-100', text: 'text-red-600' },
        medium: { bg: 'bg-amber-100', text: 'text-amber-600' },
        low: { bg: 'bg-green-100', text: 'text-green-600' }
    };
    const impact = data.impact?.toLowerCase() || 'medium';
    const colors = impactColors[impact] || impactColors.medium;

    return (
        <AnimatedNode className="min-w-[260px] bg-gradient-to-br from-red-50 to-rose-50 border border-red-200/50 hover:shadow-[0_12px_40px_rgba(239,68,68,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-red-500 to-red-600 flex items-center justify-center shadow-sm">
                            <AlertTriangle size={16} color="white" />
                        </div>
                        <span className="text-xs font-bold text-red-600 uppercase tracking-wide">Risk</span>
                    </div>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${colors.bg} ${colors.text}`}>
                        {impact} impact
                    </span>
                </div>

                <div className="text-sm font-semibold text-neutral-700 mb-3 leading-relaxed">
                    {data.label || data.risk}
                </div>

                {data.mitigation && (
                    <div className="text-xs text-neutral-600 leading-relaxed bg-white/70 p-3 rounded-lg border border-red-100">
                        <span className="font-semibold text-red-600">Mitigation:</span> {data.mitigation}
                    </div>
                )}
            </div>
        </AnimatedNode>
    );
});

// --- 10. Finding Node (Research Paper) ---
export const FindingNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[280px] bg-gradient-to-br from-violet-50 to-purple-50 border border-violet-200/50 hover:shadow-[0_12px_40px_rgba(139,92,246,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-violet-500 to-purple-600 flex items-center justify-center shadow-sm">
                        <FlaskConical size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-violet-600 uppercase tracking-wide">Finding</span>
                </div>

                <div className="text-sm font-bold text-neutral-800 mb-3 leading-relaxed">
                    {data.label || data.finding}
                </div>

                {data.evidence && (
                    <div className="text-xs text-neutral-500 italic leading-relaxed pl-3 border-l-2 border-violet-300 bg-white/50 py-2 rounded-r-lg">
                        {data.evidence}
                    </div>
                )}
            </div>
        </AnimatedNode>
    );
});

// --- 11. Objective Node (Business Document) ---
export const ObjectiveNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[280px] bg-gradient-to-br from-emerald-50 to-teal-50 border border-emerald-200/50 hover:shadow-[0_12px_40px_rgba(16,185,129,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-sm">
                        <Target size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-emerald-600 uppercase tracking-wide">Objective</span>
                </div>

                <div className="text-sm font-bold text-neutral-800 mb-3 leading-relaxed">
                    {data.label || data.objective}
                </div>

                {data.timeline && (
                    <div className="inline-flex items-center gap-2 text-emerald-600 bg-emerald-100 px-3 py-1.5 rounded-full text-xs font-medium">
                        <Clock size={12} />
                        {data.timeline}
                    </div>
                )}
            </div>

            <Handle
                type="source"
                position={Position.Right}
                isConnectable={isConnectable}
                className="!bg-gradient-to-r !from-emerald-500 !to-teal-600 !w-3 !h-3 !border-2 !border-white !shadow-md"
            />
        </AnimatedNode>
    );
});

// --- 12. Strategy Node (Business Document) ---
export const StrategyNode = memo(({ data, isConnectable }) => {
    return (
        <AnimatedNode className="min-w-[260px] hover:shadow-[0_12px_40px_rgba(16,185,129,0.15)] transition-shadow">
            <Handle
                type="target"
                position={Position.Left}
                isConnectable={isConnectable}
                className="!bg-neutral-300 !w-2.5 !h-2.5"
            />

            <div className="p-5">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-teal-500 to-cyan-500 flex items-center justify-center shadow-sm">
                        <TrendingUp size={16} color="white" />
                    </div>
                    <span className="text-xs font-bold text-teal-600 uppercase tracking-wide">Strategy</span>
                </div>

                <div className="text-sm font-semibold text-neutral-700 mb-3 leading-relaxed">
                    {data.label || data.strategy}
                </div>

                {data.rationale && (
                    <div className="text-xs text-neutral-500 leading-relaxed pl-3 border-l-2 border-teal-300 bg-neutral-50 py-2 rounded-r-lg">
                        {data.rationale}
                    </div>
                )}
            </div>
        </AnimatedNode>
    );
});

// --- Custom Animated Edge ---
export const AnimatedEdge = memo(({ id, sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, style = {}, markerEnd }) => {
    const [edgePath] = getBezierPath({
        sourceX,
        sourceY,
        sourcePosition,
        targetX,
        targetY,
        targetPosition,
    });

    return (
        <>
            <motion.path
                id={id}
                style={{
                    ...style,
                    stroke: '#d1d5db',
                    strokeWidth: 2
                }}
                d={edgePath}
                markerEnd={markerEnd}
                initial={{ pathLength: 0, opacity: 0 }}
                animate={{ pathLength: 1, opacity: 1 }}
                transition={{ duration: 0.8, ease: "easeInOut" }}
                fill="none"
                className="react-flow__edge-path"
            />
        </>
    );
});
