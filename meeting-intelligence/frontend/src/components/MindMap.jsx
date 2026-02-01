import React, { useCallback, useState, useMemo, useEffect } from 'react';
import {
    ReactFlow,
    Controls,
    Background,
    useNodesState,
    useEdgesState,
    addEdge,
    Panel,
    MarkerType,
    MiniMap
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {
    RootNode,
    TopicNode,
    ActionNode,
    DecisionNode,
    InsightNode,
    ConceptNode,
    TaskNode,
    MilestoneNode,
    RiskNode,
    FindingNode,
    ObjectiveNode,
    StrategyNode,
    AnimatedEdge
} from './MindMapNodes';
import { RotateCcw, Expand, GitBranch } from 'lucide-react';

// Define the custom types
const nodeTypes = {
    root: RootNode,
    topic: TopicNode,
    action: ActionNode,
    decision: DecisionNode,
    insight: InsightNode,
    concept: ConceptNode,
    task: TaskNode,
    milestone: MilestoneNode,
    risk: RiskNode,
    finding: FindingNode,
    objective: ObjectiveNode,
    strategy: StrategyNode
};

const edgeTypes = {
    animated: AnimatedEdge
};

// Node colors for MiniMap
const NODE_COLORS = {
    root: '#ff0071',
    topic: '#6366f1',
    action: '#10b981',
    decision: '#ff0071',
    insight: '#f59e0b',
    concept: '#3b82f6',
    task: '#f97316',
    milestone: '#eab308',
    risk: '#ef4444',
    finding: '#8b5cf6',
    objective: '#10b981',
    strategy: '#14b8a6'
};

// Builder function based on scenario
const buildGraphData = (report, scenario = 'meeting') => {
    const nodes = [];
    const edges = [];

    // Safety check
    if (!report || !report.time_blocks || !Array.isArray(report.time_blocks)) {
        nodes.push({
            id: 'root',
            type: 'root',
            data: { label: report?.room_id || 'Document Analysis' },
            position: { x: 50, y: 200 },
        });
        return { nodes, edges };
    }

    // Horizontal Spacing Constants
    const ROOT_X = 50;
    const TOPIC_X = 450;
    const DETAIL_X = 900;

    // Vertical Spacing
    const BLOCK_PADDING = 120;
    const ITEM_HEIGHT = 180;

    let currentY = 50;
    const topicPositions = [];

    // Calculate positions for each block
    report.time_blocks.forEach((block, index) => {
        const extra = block.extra_data || {};
        let itemCount = 0;

        // Count items based on scenario
        switch (scenario) {
            case 'study_notes':
                itemCount = (extra.concepts?.length || 0) + (block.key_points?.length > 0 ? 1 : 0);
                break;
            case 'project_plan':
                itemCount = (extra.milestones?.length || 0) + (extra.tasks?.length || 0) + (extra.risks?.length || 0);
                break;
            case 'research_paper':
                itemCount = (extra.findings?.length || 0) + (extra.hypotheses?.length || 0) + (block.key_points?.length > 0 ? 1 : 0);
                break;
            case 'business_document':
                itemCount = (extra.objectives?.length || 0) + (extra.strategies?.length || 0) + (extra.recommendations?.length || 0);
                break;
            default: // meeting
                itemCount = (block.action_items?.length || 0) + (block.decisions?.length || 0) + (block.key_points?.length > 0 ? 1 : 0);
        }

        const blockHeight = Math.max(itemCount * ITEM_HEIGHT, ITEM_HEIGHT);
        const topicY = currentY + (blockHeight / 2) - 50;

        topicPositions.push({
            topicY,
            startY: currentY,
            blockHeight,
            block,
            index
        });

        currentY += blockHeight + BLOCK_PADDING;
    });

    const TOTAL_HEIGHT = currentY;
    const ROOT_Y = TOTAL_HEIGHT / 2;

    // Create Root Node
    nodes.push({
        id: 'root',
        type: 'root',
        data: { label: report.room_id || 'Document Analysis' },
        position: { x: ROOT_X, y: ROOT_Y },
    });

    // Create Topics and Scenario-Specific Details
    topicPositions.forEach((pos) => {
        const { block, index, topicY, startY } = pos;
        const blockId = `block-${index}`;
        const extra = block.extra_data || {};

        // Topic Node
        nodes.push({
            id: blockId,
            type: 'topic',
            data: {
                label: block.main_topic,
                time_range: block.time_range
            },
            position: { x: TOPIC_X, y: topicY },
        });

        edges.push({
            id: `e-root-${blockId}`,
            source: 'root',
            target: blockId,
            type: 'animated',
            markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
            style: { stroke: '#d1d5db', strokeWidth: 2 }
        });

        let detailY = startY;

        // Build scenario-specific nodes
        switch (scenario) {
            case 'study_notes':
                // Concepts
                (extra.concepts || []).forEach((concept, cIndex) => {
                    const conceptId = `${blockId}-concept-${cIndex}`;
                    nodes.push({
                        id: conceptId,
                        type: 'concept',
                        data: {
                            label: concept.name || concept,
                            definition: concept.definition,
                            category: concept.category
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${conceptId}`,
                        source: blockId,
                        target: conceptId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Key Points as Insights
                if (block.key_points && block.key_points.length > 0) {
                    const kpId = `${blockId}-kp`;
                    nodes.push({
                        id: kpId,
                        type: 'insight',
                        data: { insights: block.key_points },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${kpId}`,
                        source: blockId,
                        target: kpId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                }
                break;

            case 'project_plan':
                // Milestones
                (extra.milestones || []).forEach((milestone, mIndex) => {
                    const milestoneId = `${blockId}-milestone-${mIndex}`;
                    nodes.push({
                        id: milestoneId,
                        type: 'milestone',
                        data: {
                            label: milestone.name || milestone,
                            target_date: milestone.target_date,
                            status: milestone.status
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${milestoneId}`,
                        source: blockId,
                        target: milestoneId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Tasks
                (extra.tasks || []).forEach((task, tIndex) => {
                    const taskId = `${blockId}-task-${tIndex}`;
                    nodes.push({
                        id: taskId,
                        type: 'task',
                        data: {
                            label: task.task || task,
                            owner: task.owner,
                            deadline: task.deadline,
                            priority: task.priority
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${taskId}`,
                        source: blockId,
                        target: taskId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Risks
                (extra.risks || []).forEach((risk, rIndex) => {
                    const riskId = `${blockId}-risk-${rIndex}`;
                    nodes.push({
                        id: riskId,
                        type: 'risk',
                        data: {
                            label: risk.risk || risk,
                            impact: risk.impact,
                            mitigation: risk.mitigation
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${riskId}`,
                        source: blockId,
                        target: riskId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });
                break;

            case 'research_paper':
                // Findings
                (extra.findings || []).forEach((finding, fIndex) => {
                    const findingId = `${blockId}-finding-${fIndex}`;
                    nodes.push({
                        id: findingId,
                        type: 'finding',
                        data: {
                            label: finding.finding || finding,
                            evidence: finding.evidence
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${findingId}`,
                        source: blockId,
                        target: findingId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Key Points as Insights
                if (block.key_points && block.key_points.length > 0) {
                    const kpId = `${blockId}-kp`;
                    nodes.push({
                        id: kpId,
                        type: 'insight',
                        data: { insights: block.key_points },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${kpId}`,
                        source: blockId,
                        target: kpId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                }
                break;

            case 'business_document':
                // Objectives
                (extra.objectives || []).forEach((obj, oIndex) => {
                    const objId = `${blockId}-objective-${oIndex}`;
                    nodes.push({
                        id: objId,
                        type: 'objective',
                        data: {
                            label: obj.objective || obj,
                            timeline: obj.timeline,
                            priority: obj.priority
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${objId}`,
                        source: blockId,
                        target: objId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Strategies
                (extra.strategies || []).forEach((strat, sIndex) => {
                    const stratId = `${blockId}-strategy-${sIndex}`;
                    nodes.push({
                        id: stratId,
                        type: 'strategy',
                        data: {
                            label: strat.strategy || strat,
                            rationale: strat.rationale
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${stratId}`,
                        source: blockId,
                        target: stratId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Recommendations as Actions
                (extra.recommendations || []).forEach((rec, rIndex) => {
                    const recId = `${blockId}-action-${rIndex}`;
                    nodes.push({
                        id: recId,
                        type: 'action',
                        data: {
                            label: rec.recommendation || rec,
                            assigned_to: rec.priority || 'Action'
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${recId}`,
                        source: blockId,
                        target: recId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });
                break;

            default: // meeting
                // Actions
                (block.action_items || []).forEach((action, aIndex) => {
                    const actionId = `${blockId}-action-${aIndex}`;
                    nodes.push({
                        id: actionId,
                        type: 'action',
                        data: {
                            label: action.task,
                            assigned_to: action.assigned_to
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${actionId}`,
                        source: blockId,
                        target: actionId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Decisions
                (block.decisions || []).forEach((decision, dIndex) => {
                    const decisionId = `${blockId}-decision-${dIndex}`;
                    nodes.push({
                        id: decisionId,
                        type: 'decision',
                        data: {
                            label: decision.decision,
                            rationale: decision.rationale
                        },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${decisionId}`,
                        source: blockId,
                        target: decisionId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                });

                // Insights
                if (block.key_points && block.key_points.length > 0) {
                    const kpId = `${blockId}-kp`;
                    nodes.push({
                        id: kpId,
                        type: 'insight',
                        data: { insights: block.key_points },
                        position: { x: DETAIL_X, y: detailY },
                    });
                    edges.push({
                        id: `e-${blockId}-${kpId}`,
                        source: blockId,
                        target: kpId,
                        type: 'animated',
                        markerEnd: { type: MarkerType.ArrowClosed, color: '#d1d5db' },
                        style: { stroke: '#d1d5db', strokeWidth: 2 }
                    });
                    detailY += ITEM_HEIGHT;
                }
        }
    });

    return { nodes, edges };
};

const MindMap = ({ report, scenario = 'meeting' }) => {
    // Static Initial Graph Construction
    const { nodes: staticNodes, edges: staticEdges } = useMemo(() => buildGraphData(report, scenario), [report, scenario]);

    // Visibility State (Progressive Disclosure)
    const [visibleNodeIds, setVisibleNodeIds] = useState(new Set(['root']));

    // React Flow State
    const [nodes, setNodes, onNodesChange] = useNodesState([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState([]);

    // Update Flow State based on Visibility
    useEffect(() => {
        const nextNodes = staticNodes.map(node => ({
            ...node,
            hidden: !visibleNodeIds.has(node.id)
        }));

        const nextEdges = staticEdges.map(edge => ({
            ...edge,
            hidden: !(visibleNodeIds.has(edge.source) && visibleNodeIds.has(edge.target))
        }));

        setNodes(nextNodes);
        setEdges(nextEdges);
    }, [visibleNodeIds, staticNodes, staticEdges, setNodes, setEdges]);

    // Interaction Handler
    const onNodeClick = useCallback((event, node) => {
        const childrenIds = staticEdges
            .filter(e => e.source === node.id)
            .map(e => e.target);

        if (childrenIds.length > 0) {
            setVisibleNodeIds(prev => {
                const next = new Set(prev);
                childrenIds.forEach(id => next.add(id));
                return next;
            });
        }
    }, [staticEdges]);

    const onConnect = useCallback((params) => setEdges((eds) => addEdge(params, eds)), [setEdges]);

    // Reset view helper
    const handleResetView = () => setVisibleNodeIds(new Set(['root']));
    const handleExpandAll = () => {
        const allIds = new Set(staticNodes.map(n => n.id));
        setVisibleNodeIds(allIds);
    };

    // Count visible nodes for stats
    const visibleCount = nodes.filter(n => !n.hidden).length;
    const totalCount = staticNodes.length;

    return (
        <div className="h-full w-full bg-gradient-to-br from-slate-50 to-white">
            <ReactFlow
                nodes={nodes}
                edges={edges}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                onNodeClick={onNodeClick}
                onConnect={onConnect}
                nodeTypes={nodeTypes}
                edgeTypes={edgeTypes}
                fitView
                fitViewOptions={{ padding: 0.2 }}
                minZoom={0.1}
                maxZoom={1.5}
            >
                <Background
                    color="#e2e8f0"
                    gap={40}
                    size={1}
                    variant="dots"
                />

                <Controls
                    showInteractive={false}
                    className="!bg-white !rounded-xl !border !border-neutral-200 !shadow-lg overflow-hidden"
                />

                <MiniMap
                    nodeColor={(n) => NODE_COLORS[n.type] || '#64748b'}
                    maskColor="rgba(255, 255, 255, 0.8)"
                    className="!bg-white !rounded-xl !border !border-neutral-200 !shadow-lg"
                />

                {/* Control Panel */}
                <Panel position="bottom-center" className="!mb-6">
                    <div className="bg-white/95 backdrop-blur-sm border border-neutral-200 px-5 py-3 rounded-2xl shadow-xl flex items-center gap-4">
                        <div className="flex items-center gap-2 text-sm text-neutral-600">
                            <GitBranch size={16} className="text-[#ff0071]" />
                            <span className="font-medium">{visibleCount}</span>
                            <span className="text-neutral-400">of {totalCount} nodes</span>
                        </div>

                        <div className="h-5 w-px bg-neutral-200" />

                        <button
                            onClick={handleResetView}
                            className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-neutral-600 hover:text-[#ff0071] hover:bg-pink-50 rounded-lg transition-colors"
                        >
                            <RotateCcw size={14} />
                            Reset
                        </button>

                        <button
                            onClick={handleExpandAll}
                            className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-neutral-600 hover:text-[#ff0071] hover:bg-pink-50 rounded-lg transition-colors"
                        >
                            <Expand size={14} />
                            Expand All
                        </button>
                    </div>
                </Panel>

                {/* Hint Panel */}
                <Panel position="top-left" className="!m-4">
                    <div className="bg-white/90 backdrop-blur-sm rounded-xl border border-neutral-200 shadow-lg px-4 py-3">
                        <p className="text-xs text-neutral-500">
                            <span className="font-semibold text-neutral-700">Tip:</span> Click nodes to expand
                        </p>
                    </div>
                </Panel>
            </ReactFlow>
        </div>
    );
};

export default MindMap;
