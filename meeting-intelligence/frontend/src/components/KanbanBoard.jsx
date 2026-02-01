import React from 'react';
import { CheckCircle2, Circle, Clock, AlertCircle, MoreHorizontal } from 'lucide-react';

const KanbanBoard = ({ report, scenario }) => {
    // 1. Extract items based on scenario
    const getItems = () => {
        if (!report) return { todo: [], inProgress: [], done: [] };

        // Data can be in proper report.structured_data OR legacy report root
        // If report is directly the data object, use it.
        const data = report.structured_data || report;

        // Combine all potential task sources from structured_data
        const allItems = [
            ...(data.action_items || []).map(i => ({ ...i, type: 'action', status: 'todo' })),
            ...(data.tasks || []).map(t => ({ ...t, type: 'task', status: 'todo' })),
            ...(data.decisions || []).map(d => ({ ...d, type: 'decision', status: 'done' })),

            // Fallback: check if report itself has these keys (if it was flattened)
            ...(report.action_items || []).map(i => ({ ...i, type: 'action', status: 'todo' })),
            ...(report.tasks || []).map(t => ({ ...t, type: 'task', status: 'todo' }))
        ];

        // Deduplicate by text/description
        const uniqueItems = Array.from(new Map(allItems.map(item =>
            [item.description || item.text || item.decision || item.task, item]
        )).values()).filter(item => item.description || item.text || item.decision || item.task);

        // Distribute nicely for demo purposes if status isn't explicit
        const todo = [];
        const inProgress = [];
        const done = [];

        uniqueItems.forEach((item, idx) => {
            // Respect key from API if present
            if (item.status === 'done') done.push(item);
            else if (item.status === 'in_progress') inProgress.push(item);
            else if (item.type === 'decision') done.push(item);
            else {
                // Simple round-robin for demo
                if (idx % 3 === 0) todo.push(item);
                else if (idx % 3 === 1) inProgress.push(item);
                else done.push(item);
            }
        });

        return { todo, inProgress, done };
    };

    const { todo, inProgress, done } = getItems();

    const Column = ({ title, items, color, icon: Icon, count }) => (
        <div className="flex-1 min-w-[300px] bg-slate-50/50 rounded-2xl flex flex-col h-full max-h-full border border-slate-100">
            {/* Column Header */}
            <div className="p-4 flex items-center justify-between border-b border-slate-100 bg-white/50 backdrop-blur rounded-t-2xl sticky top-0">
                <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg ${color.bg} ${color.text}`}>
                        <Icon size={16} />
                    </div>
                    <span className="font-semibold text-slate-700">{title}</span>
                    <span className="bg-slate-100 text-slate-500 px-2 py-0.5 rounded-full text-xs font-medium">
                        {count}
                    </span>
                </div>
                <button className="text-slate-400 hover:text-slate-600 transition-colors">
                    <MoreHorizontal size={16} />
                </button>
            </div>

            {/* Tasks Container */}
            <div className="p-3 overflow-y-auto flex-1 space-y-3 custom-scrollbar">
                {items.length === 0 ? (
                    <div className="text-center py-10 opacity-40">
                        <div className="w-12 h-12 border-2 border-dashed border-slate-300 rounded-xl mx-auto mb-2" />
                        <p className="text-xs font-medium text-slate-400">No items</p>
                    </div>
                ) : (
                    items.map((item, idx) => (
                        <div
                            key={idx}
                            className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm hover:shadow-md hover:border-pink-200 hover:-translate-y-0.5 transition-all cursor-pointer group"
                        >
                            <div className="flex gap-3 items-start mb-2">
                                <span className={`
                                    px-2 py-1 rounded text-[10px] uppercase font-bold tracking-wider
                                    ${item.type === 'action' ? 'bg-emerald-50 text-emerald-600' :
                                        item.type === 'decision' ? 'bg-pink-50 text-pink-600' :
                                            'bg-blue-50 text-blue-600'}
                                `}>
                                    {item.type}
                                </span>
                                {item.owner && (
                                    <span className="text-[10px] text-slate-400 bg-slate-50 px-1.5 py-0.5 rounded ml-auto">
                                        {item.owner}
                                    </span>
                                )}
                            </div>

                            <p className="text-sm text-slate-700 font-medium leading-relaxed mb-3">
                                {item.description || item.text || item.decision}
                            </p>

                            <div className="flex items-center justify-between pt-2 border-t border-slate-50">
                                <div className="flex items-center gap-2">
                                    {/* Fake Avatar */}
                                    <div className="w-6 h-6 rounded-full bg-gradient-to-br from-slate-100 to-slate-200 flex items-center justify-center text-[10px] font-bold text-slate-500">
                                        {(item.owner || "AI").charAt(0)}
                                    </div>
                                </div>
                                <div className="text-[10px] text-slate-400 font-medium bg-slate-50 px-2 py-1 rounded-full group-hover:bg-pink-50 group-hover:text-pink-500 transition-colors">
                                    Priority: High
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );

    return (
        <div className="h-full w-full bg-white p-6 overflow-x-auto">
            <div className="flex gap-6 h-full min-w-max pb-2">
                <Column
                    title="To Do"
                    items={todo}
                    count={todo.length}
                    icon={Circle}
                    color={{ bg: 'bg-slate-100', text: 'text-slate-600' }}
                />
                <Column
                    title="In Progress"
                    items={inProgress}
                    count={inProgress.length}
                    icon={Clock}
                    color={{ bg: 'bg-blue-50', text: 'text-blue-600' }}
                />
                <Column
                    title="Completed"
                    items={done}
                    count={done.length}
                    icon={CheckCircle2}
                    color={{ bg: 'bg-emerald-50', text: 'text-emerald-600' }}
                />
            </div>
        </div>
    );
};

export default KanbanBoard;
