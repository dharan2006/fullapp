export const SCENARIO_CONFIG = {
    study_notes: {
        label: "Study Notes",
        description: "Extract concepts, definitions, and relationships for learning.",
        visualization: "KnowledgeGraph",
        nodeTypes: ["Concept"],
    },
    meeting: {
        label: "Meeting",
        description: "Extract action items, decisions, and speaker networks.",
        visualization: "NetworkGraph",
        nodeTypes: ["Person", "Task", "Decision"],
    },
    project_plan: {
        label: "Project Plan",
        description: "Extract milestones, dependencies, and timeline.",
        visualization: "Timeline",
        nodeTypes: ["Milestone", "Task"]
    },
    research_paper: {
        label: "Research Paper",
        description: "Extract hypotheses, findings, and methodology.",
        visualization: "ClusterView",
        nodeTypes: ["Hypothesis", "Finding"]
    },
    business_doc: {
        label: "Business Doc",
        description: "Extract strategies, objectives, and KPIs.",
        visualization: "KPIBoard",
        nodeTypes: ["Objective", "Strategy"]
    }
};
