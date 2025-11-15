"""
Graph Converter: Convert BasicGraph to st-link-analysis format

Purpose:
- Transform extracted entities into visual graph nodes and edges
- Support incremental complexity (basic entities → full ODG)
"""

from typing import Dict, List, Any

def basic_graph_to_cytoscape(model: Dict[str, Any]) -> Dict[str, List]:
    """
    Convert BasicGraph model to Cytoscape.js format for st-link-analysis.
    
    Args:
        model: Dict with personas, activities, outputs, tool_functions
        
    Returns:
        Dict with 'nodes' and 'edges' lists
    """
    nodes = []
    edges = []
    
    # Convert Personas to nodes
    for persona in model.get("personas", []):
        nodes.append({
            "data": {
                "id": persona.get("id"),
                "label": "Persona",
                "name": persona.get("name"),
                "type": "persona"
            },
            "classes": "persona-node"
        })
    
    # Convert Outputs to nodes
    for output in model.get("outputs", []):
        nodes.append({
            "data": {
                "id": output.get("id"),
                "label": "Output",
                "name": output.get("name"),
                "type": "output"
            },
            "classes": "output-node"
        })
    
    # Convert Tools to nodes
    for tool in model.get("tool_functions", []):
        nodes.append({
            "data": {
                "id": tool.get("id"),
                "label": "Tool",
                "name": tool.get("name"),
                "type": "tool"
            },
            "classes": "tool-node"
        })
    
    # Convert Quality issues to nodes
    for quality in model.get("qualities", []):
        nodes.append({
            "data": {
                "id": quality.get("id"),
                "label": "Quality",
                "name": quality.get("name"),
                "description": quality.get("description", ""),
                "type": "quality"
            },
            "classes": "quality-node"
        })
        
        # Create edge to affected entity if specified
        if quality.get("affects_entity_id"):
            edges.append({
                "data": {
                    "id": f"edge_{quality.get('id')}_{quality.get('affects_entity_id')}",
                    "source": quality.get("id"),
                    "target": quality.get("affects_entity_id"),
                    "type": "AFFECTS",
                    "label": "affects"
                },
                "classes": "affects-edge"
            })
    
    # Convert Activities to nodes and create edges
    for activity in model.get("activities", []):
        activity_id = activity.get("id")
        
        nodes.append({
            "data": {
                "id": activity_id,
                "label": "Activity",
                "name": activity.get("name"),
                "type": "activity"
            },
            "classes": "activity-node"
        })
        
        # Create edges for relationships
        if activity.get("performed_by"):
            edges.append({
                "data": {
                    "id": f"edge_{activity.get('performed_by')}_{activity_id}",
                    "source": activity.get("performed_by"),
                    "target": activity_id,
                    "type": "PERFORMED_BY",
                    "label": "performs"
                },
                "classes": "performed-by-edge"
            })
        
        if activity.get("produces"):
            edges.append({
                "data": {
                    "id": f"edge_{activity_id}_{activity.get('produces')}",
                    "source": activity_id,
                    "target": activity.get("produces"),
                    "type": "PRODUCES",
                    "label": "produces"
                },
                "classes": "produces-edge"
            })
        
        if activity.get("uses_tool"):
            edges.append({
                "data": {
                    "id": f"edge_{activity_id}_{activity.get('uses_tool')}",
                    "source": activity_id,
                    "target": activity.get("uses_tool"),
                    "type": "USES_TOOL",
                    "label": "uses"
                },
                "classes": "uses-tool-edge"
            })
        
        # CRITICAL: Add DEPENDS_ON edge if activity depends on an output
        if activity.get("depends_on_output"):
            edges.append({
                "data": {
                    "id": f"edge_{activity.get('depends_on_output')}_{activity_id}",
                    "source": activity.get("depends_on_output"),
                    "target": activity_id,
                    "type": "DEPENDS_ON",
                    "label": "feeds into"
                },
                "classes": "depends-on-edge"
            })
    
    return {
        "nodes": nodes,
        "edges": edges
    }


def get_node_styles():
    """Define visual styles for different node types."""
    try:
        from st_link_analysis import NodeStyle
        
        return [
            NodeStyle(
                label="Persona",
                color="#FF7F3E",  # Orange
                caption="name",
                icon="group"
            ),
            NodeStyle(
                label="Activity",
                color="#4CAF50",  # Green
                caption="name",
                icon="settings"
            ),
            NodeStyle(
                label="Output",
                color="#2A629A",  # Blue
                caption="name",
                icon="description"
            ),
            NodeStyle(
                label="Tool",
                color="#7E60BF",  # Purple
                caption="name",
                icon="computer"
            ),
            NodeStyle(
                label="Quality",
                color="#E74C3C",  # Red
                caption="name",
                icon="warning"
            ),
        ]
    except ImportError:
        return []


def get_edge_styles():
    """Define visual styles for different edge types."""
    try:
        from st_link_analysis import EdgeStyle
        
        return [
            EdgeStyle(
                label="PERFORMED_BY",
                directed=True,
                caption="label"
            ),
            EdgeStyle(
                label="PRODUCES",
                directed=True,
                caption="label"
            ),
            EdgeStyle(
                label="USES_TOOL",
                directed=True,
                caption="label"
            ),
            EdgeStyle(
                label="DEPENDS_ON",
                directed=True,
                caption="label"
            ),
            EdgeStyle(
                label="AFFECTS",
                directed=True,
                caption="label"
            ),
        ]
    except ImportError:
        return []
