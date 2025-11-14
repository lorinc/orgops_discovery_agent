from typing import List, Literal, Optional, Any, Dict
from datetime import datetime
from pydantic.v1 import BaseModel, Field

# --- 1. Enumerations and Type Definitions ---

EntityType = Literal[
    "OUTPUT",
    "PERSONA",
    "TOOL_FUNCTION",
    "ACTIVITY",
    "STEP",
    "PROCESS",
    "QUALITY",
]
"""Canonical entity types used for Foreign Key resolution."""

MetricType = Literal[
    "numeric",
    "boolean",
    "categorical",
]
"""Type of the measured value (e.g., float for numeric, bool for boolean)."""

ConfidenceLevel = Literal[
    "Direct",
    "Implied",
    "Inferred",
    "null",
]
"""
Context: The highest level of confidence the LLM has in the QUALITY's current 'value'.
'Direct': User explicitly stated the value.
'Implied': Value was logically derived from user's strong qualitative statement (e.g., 'crap' -> 0.1).
'Inferred': Value/concept was added to satisfy a mandatory structural rule (e.g., synthetic entity links).
"""

ReferenceType = Literal[
    "User Quote",
    "LLM Inference",
    "Rule Instantiation",
]
"""The method by which a journal entry's assertion was made."""

# --- 2. Journal and Quality Models ---

class JournalEntry(BaseModel):
    """
    NEW: Represents a single assertion or inference step for a QUALITY entity's value.
    This structure is part of the 'derivation_journal' list.
    """
    timestamp: datetime = Field(
        ...,
        description="The UTC timestamp when the assertion or inference was made."
    )
    source_text: str = Field(
        ...,
        description="The specific user quote or the basis of the LLM's inference (e.g., 'Salesforce quality is crap')."
    )
    reference_type: ReferenceType = Field(
        ...,
        description="The method by which the fact was introduced (User Quote, LLM Inference, Rule Instantiation)."
    )
    value_asserted: Any = Field(
        ...,
        description="The value asserted at this step (can be 'crap' string or a quantified 0.2 float)."
    )

class Quality(BaseModel):
    """
    The QUALITY entity captures any measurable or evaluative attribute of another entity.
    It includes full traceability metadata. (Rule 1 is relaxed: entities don't require quality).
    """
    quality_id: str = Field(..., description="Primary Key.")
    name: str = Field(..., description="Descriptive name (e.g., 'Data Accuracy', 'Throughput').")
    
    target_entity_id: str = Field(
        ...,
        description="Foreign Key: The ID of the entity this Quality describes."
    )
    target_entity_type: EntityType = Field(
        ...,
        description="Required to resolve the target FK (e.g., OUTPUT, PERSONA)."
    )
    
    metric_type: MetricType = Field(..., description="Type of the value: numeric, boolean, or categorical.")
    value: Any = Field(..., description="The current, authoritative value (float, bool, or str) based on the journal.")
    weight: float = Field(..., ge=0.0, le=1.0, description="Importance for aggregation/reporting (0.0 to 1.0).")
    exists: bool = Field(
        ...,
        description="True if this quality metric/assertion is actively tracked/relevant."
    )
    is_synthetic: bool = Field(
        ...,
        description="True if this QUALITY was created by the model (e.g., 'Impact of Missing Data')."
    )

    # NEW TRACEABILITY FIELDS
    source_confidence: ConfidenceLevel = Field(
        ...,
        description="Highest confidence level assigned to the current 'value' (Direct, Implied, Inferred, or null)."
    )
    derivation_journal: List[JournalEntry] = Field(
        ...,
        description="A list documenting all conversational assertions or inferences that led to the current 'value'."
    )

# --- 3. Base and Common Entity Models ---

class BaseEntity(BaseModel):
    """Base model for all canonical entities except QUALITY."""
    id: str = Field(..., description="Primary Key for the entity.")
    name: str = Field(..., description="The name of the entity.")
    
    exists: bool = Field(
        ...,
        description="True if the entity is present/active; False if intended but missing, broken, or inactive."
    )
    is_synthetic: bool = Field(
        ...,
        description="True if this entity was created by the model to satisfy a mandatory link (e.g., synthetic persona). False otherwise."
    )
    
    quality_dimensions: List[str] = Field(
        default_factory=list,
        description="List of FKs (quality_id strings) to associated QUALITY entities (Optional, due to relaxed Rule 1)."
    )

# --- 4. Operational Entity Models ---

class Persona(BaseEntity):
    """Operationally distinct group of people producing outputs."""
    operational_characteristics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional non-canonical characteristics (e.g., 'TeamSize': 5)."
    )
    kind_of: Optional[str] = Field(
        None,
        description="Optional FK to another entity defining its type (TAXONOMY/KIND_OF)."
    )

class ToolFunction(BaseEntity):
    """Enabler used in activities (System, Application, Hardware)."""
    tool_type: Literal["software", "hardware", "space", "other"] = Field(
        ...,
        description="The type of the tool."
    )
    kind_of: Optional[str] = Field(
        None,
        description="Optional FK to another entity defining its type (TAXONOMY/KIND_OF)."
    )

class Step(BaseEntity):
    """Single procedural unit within a process."""
    description: str = Field(..., description="Detailed description of the step.")
    sequence_order: int = Field(..., description="The required order within the process.")
    
    part_of: str = Field(
        ...,
        description="MANDATORY FK to the parent PROCESS ID. If not mentioned, link to a synthetic PROCESS."
    )
    kind_of: Optional[str] = Field(
        None,
        description="Optional FK to another entity defining its type (TAXONOMY/KIND_OF)."
    )

class Process(BaseEntity):
    """Ordered set of steps achieving a business goal."""
    description: str = Field(..., description="Detailed description of the process.")
    kind_of: Optional[str] = Field(
        None,
        description="Optional FK to another entity defining its type (TAXONOMY/KIND_OF)."
    )

class Output(BaseEntity):
    """Thing that exists or should exist and affects other outputs (Deliverable, Data, Policy)."""
    owner: str = Field(
        ...,
        description="FK to the PERSONA ID responsible for this output. If absent in text, link to a synthetic PERSONA."
    )
    kind_of: Optional[str] = Field(
        None,
        description="Optional FK to another entity defining its type (TAXONOMY/KIND_OF)."
    )

class Activity(BaseEntity):
    """
    The central entity. Aggregate of executions of an action.
    This entity enforces the mandatory structural closure.
    """
    # MANDATORY 1:1 LINKS
    produces: str = Field(
        ...,
        description="MANDATORY FK to the single OUTPUT ID created by this activity (Rule 3/4)."
    )
    performed_by: str = Field(
        ...,
        description="MANDATORY FK to the single PERSONA ID. Use synthetic PERSONA if performer is not explicit."
    )
    uses_tool: str = Field(
        ...,
        description="MANDATORY FK to the single TOOL_FUNCTION ID. Use synthetic TOOL_FUNCTION if tool is not explicit."
    )
    executes: str = Field(
        ...,
        description="MANDATORY FK to the single STEP ID this activity performs. Use synthetic STEP if not explicit."
    )
    
    # N:M LINK (OPTIONAL)
    depends_on_output_ids: List[str] = Field(
        default_factory=list,
        description="List of FKs to upstream OUTPUT IDs this activity requires."
    )
    kind_of: Optional[str] = Field(
        None,
        description="Optional FK to another entity defining its type (TAXONOMY/KIND_OF)."
    )

# --- 5. Relationship Model for DEPENDS_ON ---

class DependsOnRelationship(BaseModel):
    """
    Represents an instance of the DEPENDS_ON relationship between ACTIVITY and OUTPUT.
    This is necessary to carry the propagation factor.
    """
    activity_id: str = Field(..., description="FK from ACTIVITY.")
    output_id: str = Field(..., description="FK to upstream OUTPUT.")
    
    exists: bool = Field(
        ...,
        description="True if the dependency is active. False if intended but broken/inactive."
    )
    propagation_factor: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="The coefficient (0.0 to 1.0) used to model quality propagation along this dependency path."
    )

# --- 6. Main Graph Model ---

class OperationalGraph(BaseModel):
    """
    The root model holding all seven canonical entity sets and the explicit
    DEPENDS_ON relationship set.
    """
    outputs: List[Output] = Field(default_factory=list)
    personas: List[Persona] = Field(default_factory=list)
    tool_functions: List[ToolFunction] = Field(default_factory=list)
    steps: List[Step] = Field(default_factory=list)
    processes: List[Process] = Field(default_factory=list)
    activities: List[Activity] = Field(default_factory=list)
    qualities: List[Quality] = Field(default_factory=list)
    
    # Explicit Relationship List (only DEPENDS_ON needs a separate model for its attribute)
    depends_on_relationships: List[DependsOnRelationship] = Field(default_factory=list)

    # Note: Other relationships (PRODUCES, PERFORMED_BY, etc.) are implicitly captured
    # as mandatory FKs within the Activity/Step entities.