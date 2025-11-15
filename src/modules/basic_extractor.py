"""
Basic Extraction Module for H-002 Testbed

Purpose:
- Extract basic entities (Persona, Activity, Output, Tool) from text
- No mandatory closure yet (incremental complexity)
- Direct Pydantic output via DSPy

Complexity Level: 1 (Basic)
- ✅ Extract 4 core entities
- ⏳ Mandatory closure (synthetic entities)
- ⏳ Multi-step extraction (entity matching)
- ⏳ Meta-talk filtering
- ⏳ QUALITY entities
- ⏳ DEPENDS_ON relationships
"""

import dspy
from typing import List, Optional
from pydantic import BaseModel, Field

# Simplified models for basic extraction (no closure yet)
class BasicPersona(BaseModel):
    """Simplified Persona for basic extraction."""
    id: str = Field(..., description="Unique identifier (snake_case)")
    name: str = Field(..., description="Display name")
    exists: bool = Field(default=True, description="True if present/active")
    is_synthetic: bool = Field(default=False, description="True if placeholder")

class BasicToolFunction(BaseModel):
    """Simplified Tool for basic extraction."""
    id: str = Field(..., description="Unique identifier (snake_case)")
    name: str = Field(..., description="Display name")
    tool_type: str = Field(default="software", description="Type of tool")
    exists: bool = Field(default=True, description="True if present/active")
    is_synthetic: bool = Field(default=False, description="True if placeholder")

class BasicOutput(BaseModel):
    """Simplified Output for basic extraction.
    
    Note: Ownership is captured via activity.performed_by, not directly on output.
    The persona who performs the activity that produces this output is the owner.
    """
    id: str = Field(..., description="Unique identifier (snake_case)")
    name: str = Field(..., description="Display name")
    exists: bool = Field(default=True, description="True if present/active")
    is_synthetic: bool = Field(default=False, description="True if placeholder")

class BasicActivity(BaseModel):
    """Simplified Activity for basic extraction."""
    id: str = Field(..., description="Unique identifier (snake_case)")
    name: str = Field(..., description="Display name")
    produces: Optional[str] = Field(None, description="FK to Output ID (optional for now)")
    performed_by: Optional[str] = Field(None, description="FK to Persona ID (optional for now)")
    uses_tool: Optional[str] = Field(None, description="FK to Tool ID (optional for now)")
    depends_on_output: Optional[str] = Field(None, description="FK to Output ID that this activity depends on")
    exists: bool = Field(default=True, description="True if present/active")
    is_synthetic: bool = Field(default=False, description="True if placeholder")

class BasicQuality(BaseModel):
    """Simplified Quality issue for basic extraction."""
    id: str = Field(..., description="Unique identifier (snake_case)")
    name: str = Field(..., description="Display name of the quality issue")
    description: str = Field(..., description="Description of the quality problem")
    affects_entity_id: Optional[str] = Field(None, description="ID of entity affected by this quality issue")
    affects_entity_type: Optional[str] = Field(None, description="Type of entity affected (output, tool, activity, etc.)")

class BasicGraph(BaseModel):
    """Simplified graph for basic extraction.
    
    Note: Dependencies are stored in activity.depends_on_output field,
    not as separate relationship objects.
    """
    personas: List[BasicPersona] = Field(default_factory=list)
    tool_functions: List[BasicToolFunction] = Field(default_factory=list)
    outputs: List[BasicOutput] = Field(default_factory=list)
    activities: List[BasicActivity] = Field(default_factory=list)
    qualities: List[BasicQuality] = Field(default_factory=list)


class ExtractBasicEntitiesSignature(dspy.Signature):
    """Extract organizational entities and dependencies from conversational text.
    
    Task: Identify and extract Personas (teams/people), Activities (processes), 
    Outputs (deliverables/data), Tools (systems), and Quality issues from the user's description.
    
    Rules:
    1. Use snake_case for IDs (e.g., "marketing_team", "create_forecasts")
    2. Extract only entities explicitly mentioned in the text
    3. Set exists=True for all real entities
    4. Link activities to their personas, outputs, and tools when clear
    5. **CRITICAL**: When an activity uses/consumes an output, set activity.depends_on_output to that output's ID
    6. Extract quality issues (staleness, errors, breakage) as Quality entities
    7. Link quality issues to affected entities via affects_entity_id and affects_entity_type
    
    Example 1 - Basic extraction:
    Input: "Marketing creates campaign forecasts in HubSpot"
    Output:
    - Persona: marketing_team (Marketing)
    - Activity: create_forecasts (Create campaign forecasts)
    - Output: campaign_forecasts (Campaign forecasts)
    - Tool: hubspot (HubSpot)
    - Links: activity.performed_by=marketing_team, activity.produces=campaign_forecasts, activity.uses_tool=hubspot
    
    Example 2 - With dependencies:
    Input: "Sales uses those forecasts to build pipeline projections in Salesforce"
    Output:
    - Persona: sales_team (Sales)
    - Activity: build_projections (Build pipeline projections)
    - Output: pipeline_projections (Pipeline projections)
    - Tool: salesforce (Salesforce)
    - Links: activity.performed_by=sales_team, activity.produces=pipeline_projections, activity.uses_tool=salesforce, activity.depends_on_output=campaign_forecasts
    
    Example 3 - With quality issues:
    Input: "The data is stale and the integration keeps breaking"
    Output:
    - Quality: data_staleness (Data is stale) - affects previous output
    - Quality: integration_breakage (Integration keeps breaking) - affects previous tool
    """
    
    user_text: str = dspy.InputField(desc="User's conversational text describing organizational facts")
    extracted_graph: BasicGraph = dspy.OutputField(desc="Extracted entities in BasicGraph format")


class AnalyzeDependenciesSignature(dspy.Signature):
    """Analyze text to identify which activities depend on which outputs.
    
    Task: Look for phrases indicating consumption, usage, or dependency:
    - "uses those forecasts"
    - "based on the data"
    - "from the reports"
    - "takes the output"
    
    Output a list of dependencies in format: "activity_id depends_on output_id"
    """
    
    user_text: str = dspy.InputField(desc="User's text describing processes")
    entities_json: str = dspy.InputField(desc="JSON of extracted entities (activities and outputs)")
    dependencies: str = dspy.OutputField(desc="List of dependencies, one per line: 'activity_id depends_on output_id'")


class BasicExtractor(dspy.Module):
    """
    Basic entity extraction module (Complexity Level 1).
    
    Purpose:
    - Extract 4 core entity types from text
    - Detect DEPENDS_ON relationships between activities and outputs
    - Extract quality issues
    - Foundation for incremental complexity
    
    Role in Execution:
    - Receives user text
    - Calls LLM to extract entities
    - Analyzes dependencies explicitly
    - Returns BasicGraph with entities and relationships
    
    Assumptions:
    - Text contains explicit entity mentions
    - No entity matching across turns yet (stateless)
    - No synthetic entities yet
    """
    
    def __init__(self):
        super().__init__()
        self.extract = dspy.ChainOfThought(ExtractBasicEntitiesSignature)
        self.analyze_deps = dspy.ChainOfThought(AnalyzeDependenciesSignature)
    
    def forward(self, user_text: str) -> BasicGraph:
        """
        Extract basic entities from user text with dependency analysis.
        
        Args:
            user_text: User's conversational input
            
        Returns:
            BasicGraph with extracted entities and dependencies
        """
        # Step 1: Extract entities
        print(f"[DEBUG] Step 1: Extracting entities from: {user_text[:50]}...")
        result = self.extract(user_text=user_text)
        graph = result.extracted_graph
        print(f"[DEBUG] Extracted: {len(graph.activities)} activities, {len(graph.outputs)} outputs, {len(graph.qualities)} qualities")
        
        # Step 2: Analyze dependencies explicitly
        if graph.activities and graph.outputs:
            print(f"[DEBUG] Step 2: Analyzing dependencies...")
            entities_summary = {
                "activities": [{"id": a.id, "name": a.name} for a in graph.activities],
                "outputs": [{"id": o.id, "name": o.name} for o in graph.outputs]
            }
            
            import json
            dep_result = self.analyze_deps(
                user_text=user_text,
                entities_json=json.dumps(entities_summary, indent=2)
            )
            
            print(f"[DEBUG] Dependency analysis result: {dep_result.dependencies}")
            
            # Parse dependencies and update activities
            if dep_result.dependencies:
                for line in dep_result.dependencies.strip().split('\n'):
                    print(f"[DEBUG] Parsing line: {line}")
                    if 'depends_on' in line.lower():
                        parts = line.split()
                        if len(parts) >= 3:
                            activity_id = parts[0]
                            output_id = parts[-1]
                            print(f"[DEBUG] Found dependency: {activity_id} -> {output_id}")
                            
                            # Find and update activity
                            for activity in graph.activities:
                                if activity.id == activity_id:
                                    activity.depends_on_output = output_id
                                    print(f"[DEBUG] Updated activity {activity_id}.depends_on_output = {output_id}")
                                    break
        else:
            print(f"[DEBUG] Skipping dependency analysis (activities={len(graph.activities)}, outputs={len(graph.outputs)})")
        
        return graph


def extract_from_text(text: str, llm_client=None) -> dict:
    """
    Convenience function for testbed integration.
    
    Args:
        text: User input text
        llm_client: Optional DSPy LLM client (already configured in dspy.settings)
        
    Returns:
        Dict representation of BasicGraph
    
    Note:
        Assumes dspy.settings.configure(lm=llm_client) has already been called
        by the caller. This avoids threading issues in Streamlit.
    """
    # Don't configure here - assume already configured by caller
    extractor = BasicExtractor()
    graph = extractor.forward(user_text=text)
    
    return graph.dict()
