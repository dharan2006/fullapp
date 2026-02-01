import React, { useCallback, useMemo, useEffect } from 'react';
import {
    ReactFlow,
    Background,
    Controls,
    MiniMap,
    useNodesState,
    useEdgesState,
    MarkerType,
    Panel
} from '@xyflow/react';
import dagre from 'dagre';
import '@xyflow/react/dist/style.css';
import { Network, ZoomIn, ZoomOut, Maximize2 } from 'lucide-react';

// --- Color Palette ---
const COLORS = {
    PERSON: { bg: '#fdf2f8', border: '#ec4899', text: '#be185d' },
    PROJECT: { bg: '#f5f3ff', border: '#8b5cf6', text: '#6d28d9' },
    TOOL: { bg: '#ecfdf5', border: '#10b981', text: '#047857' },
    ORGANIZATION: { bg: '#fffbeb', border: '#f59e0b', text: '#b45309' },
    CONCEPT: { bg: '#eff6ff', border: '#3b82f6', text: '#1d4ed8' },
    TASK: { bg: '#fff1f2', border: '#f43f5e', text: '#be123c' },
    METRIC: { bg: '#f0fdf4', border: '#22c55e', text: '#15803d' },
    TOPIC: { bg: '#fdf4ff', border: '#d946ef', text: '#a21caf' },
    DEFAULT: { bg: '#f8fafc', border: '#64748b', text: '#334155' }
};

// --- Layout Helper ---
const dagreGraph = new dagre.graphlib.Graph();
dagreGraph.setDefaultEdgeLabel(() => ({}));

const nodeWidth = 200;
const nodeHeight = 70;

const getLayoutedElements = (nodes, edges, direction = 'LR') => {
    dagreGraph.setGraph({ rankdir: direction, ranksep: 80, nodesep: 50 });

    nodes.forEach((node) => {
        dagreGraph.setNode(node.id, { width: nodeWidth, height: nodeHeight });
    });

    edges.forEach((edge) => {
        dagreGraph.setEdge(edge.source, edge.target);
    });

    dagre.layout(dagreGraph);

    const layoutedNodes = nodes.map((node) => {
        const nodeWithPosition = dagreGraph.node(node.id);
        node.targetPosition = direction === 'LR' ? 'left' : 'top';
        node.sourcePosition = direction === 'LR' ? 'right' : 'bottom';

        node.position = {
            x: nodeWithPosition.x - nodeWidth / 2,
            y: nodeWithPosition.y - nodeHeight / 2,
        };

        return node;
    });

    return { nodes: layoutedNodes, edges };
};

// --- Custom Node Component ---
const CustomNode = ({ data }) => {
    const colors = COLORS[data.type?.toUpperCase()] || COLORS.DEFAULT;

    return (
        <div
            className="px-4 py-3 rounded-xl shadow-lg border-2 transition-all duration-200 hover:scale-105 hover:shadow-xl cursor-pointer"
            style={{
                background: colors.bg,
                borderColor: colors.border,
                minWidth: '160px',
                maxWidth: '220px'
            }}
        >
            <div
                className="text-[10px] font-bold uppercase tracking-wider mb-1 opacity-80"
                style={{ color: colors.text }}
            >
                {data.type || 'Node'}
            </div>
            <div
                className="text-sm font-semibold leading-tight"
                style={{ color: colors.text }}
            >
                {data.label}
            </div>
        </div>
    );
};

const nodeTypes = {
    custom: CustomNode
};

// --- Component ---
const KnowledgeGraph = ({ graphData }) => {
    const { initialNodes, initialEdges } = useMemo(() => {
        // Handle various data formats
        const rawNodes = graphData?.nodes || [];
        const rawEdges = graphData?.edges || [];

        if (rawNodes.length === 0) {
            return { initialNodes: [], initialEdges: [] };
        }

        const flowNodes = rawNodes.map(node => ({
            id: node.id,
            type: 'custom',
            data: { label: node.label, type: node.type },
            position: { x: 0, y: 0 },
        }));

        const validNodeIds = new Set(flowNodes.map(n => n.id));

        const flowEdges = rawEdges
            .filter(edge => validNodeIds.has(edge.source) && validNodeIds.has(edge.target))
            .map((edge, idx) => ({
                id: `e${idx}`,
                source: edge.source,
                target: edge.target,
                label: edge.relation,
                type: 'smoothstep',
                animated: true,
                labelStyle: {
                    fill: '#64748b',
                    fontWeight: 600,
                    fontSize: 10,
                    background: 'white',
                    padding: '2px 4px',
                    borderRadius: '4px'
                },
                labelBgStyle: {
                    fill: 'white',
                    fillOpacity: 0.9,
                },
                labelBgPadding: [4, 2],
                style: {
                    stroke: '#94a3b8',
                    strokeWidth: 2
                },
                markerEnd: {
                    type: MarkerType.ArrowClosed,
                    color: '#94a3b8',
                    width: 20,
                    height: 20
                },
            }));

        return getLayoutedElements(flowNodes, flowEdges);
    }, [graphData]);

    const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
    const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);

    useEffect(() => {
        setNodes(initialNodes);
        setEdges(initialEdges);
    }, [initialNodes, initialEdges, setNodes, setEdges]);

    // Empty state
    if (!graphData || !graphData.nodes || graphData.nodes.length === 0) {
        return (
            <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-neutral-50 to-neutral-100">
                <div className="text-center p-8">
                    <div className="w-20 h-20 rounded-2xl bg-neutral-100 flex items-center justify-center mx-auto mb-4">
                        <Network size={40} className="text-neutral-300" />
                    </div>
                    <h3 className="text-lg font-semibold text-neutral-600 mb-2">
                        No Knowledge Graph Data
                    </h3>
                    <p className="text-neutral-400 text-sm max-w-xs">
                        The AI didn't extract any entities or relationships from this document.
                        Try uploading a more structured document.
                    </p>
                </div>
            </div>
        );
    }

    return (
        <div className="w-full h-full bg-gradient-to-br from-slate-50 to-white">
            <ReactFlow
                nodes={nodes}
                edges={edges}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                nodeTypes={nodeTypes}
                fitView
                fitViewOptions={{ padding: 0.3 }}
                minZoom={0.3}
                maxZoom={1.5}
            >
                <Background
                    color="#e2e8f0"
                    gap={30}
                    size={1}
                    variant="dots"
                />

                <Controls
                    showInteractive={false}
                    className="!bg-white !rounded-xl !border !border-neutral-200 !shadow-lg overflow-hidden"
                />

                <MiniMap
                    nodeStrokeColor={(n) => {
                        const colors = COLORS[n.data?.type?.toUpperCase()] || COLORS.DEFAULT;
                        return colors.border;
                    }}
                    nodeColor={(n) => {
                        const colors = COLORS[n.data?.type?.toUpperCase()] || COLORS.DEFAULT;
                        return colors.bg;
                    }}
                    maskColor="rgba(255, 255, 255, 0.8)"
                    className="!bg-white !rounded-xl !border !border-neutral-200 !shadow-lg"
                />

                {/* Legend Panel */}
                <Panel position="top-left" className="!m-4">
                    <div className="bg-white/90 backdrop-blur-sm rounded-xl border border-neutral-200 shadow-lg p-4">
                        <h4 className="text-xs font-bold text-neutral-400 uppercase tracking-wider mb-3">
                            Entity Types
                        </h4>
                        <div className="space-y-2">
                            {Object.entries(COLORS).filter(([key]) => key !== 'DEFAULT').slice(0, 5).map(([type, colors]) => (
                                <div key={type} className="flex items-center gap-2">
                                    <div
                                        className="w-3 h-3 rounded-full border-2"
                                        style={{ background: colors.bg, borderColor: colors.border }}
                                    />
                                    <span className="text-xs text-neutral-600 capitalize">
                                        {type.toLowerCase()}
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                </Panel>

                {/* Info Panel */}
                <Panel position="bottom-left" className="!m-4">
                    <div className="bg-white/90 backdrop-blur-sm rounded-xl border border-neutral-200 shadow-lg px-4 py-3">
                        <div className="flex items-center gap-4 text-sm">
                            <div className="flex items-center gap-2">
                                <div className="w-6 h-6 rounded-lg bg-[#ff0071]/10 flex items-center justify-center">
                                    <Network size={12} className="text-[#ff0071]" />
                                </div>
                                <span className="font-semibold text-neutral-700">{nodes?.length || 0}</span>
                                <span className="text-neutral-400">nodes</span>
                            </div>
                            <div className="h-4 w-px bg-neutral-200" />
                            <div className="flex items-center gap-2">
                                <span className="font-semibold text-neutral-700">{edges?.length || 0}</span>
                                <span className="text-neutral-400">connections</span>
                            </div>
                        </div>
                    </div>
                </Panel>
            </ReactFlow>
        </div>
    );
};

export default KnowledgeGraph;
