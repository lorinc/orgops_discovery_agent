```mermaid
erDiagram
    %% --- Entities ---
    
    ACTIVITY {
        string id PK
        bool is_synthetic "Mandatory Placeholder Flag"
        string name
        string produces FK "MANDATORY 1:1"
        string performed_by FK "MANDATORY 1:1"
        string uses_tool FK "MANDATORY 1:1"
        string executes FK "MANDATORY n:1"
    }
    
    OUTPUT {
        string id PK
        bool is_synthetic
        string name
        string owner FK
    }
    
    PERSONA {
        string id PK
        bool is_synthetic
        string name
    }
    
    TOOL_FUNCTION {
        string id PK
        bool is_synthetic
        string name
        string tool_type
    }
    
    STEP {
        string id PK
        bool is_synthetic
        string name
        string part_of FK "MANDATORY n:1"
    }
    
    PROCESS {
        string id PK
        bool is_synthetic
        string name
    }
    
    QUALITY {
        string quality_id PK
        bool is_synthetic
        string target_entity_id
        string metric_type
        float value
        enum source_confidence "Direct|Implied|Inferred"
        json derivation_journal "History of Assertions (NEW)"
    }
    
    %% --- MANDATORY STRUCTURAL LINKS (Closed Closure Rules) ---
    
    ACTIVITY ||--|{ OUTPUT : PRODUCES
    ACTIVITY ||--|{ PERSONA : PERFORMED_BY
    ACTIVITY ||--|{ TOOL_FUNCTION : USES_TOOL
    
    ACTIVITY ||--|{ STEP : EXECUTES
    STEP ||--|{ PROCESS : PART_OF
    
    %% --- OPTIONAL/VARIABLE LINKS ---

    %% DEPENDS_ON: The only relationship with a mandatory custom attribute (propagation_factor)
    ACTIVITY }o--o{ OUTPUT : DEPENDS_ON_with_propagation_factor

    %% QUALITY Linkage (Conceptual - links to all 7 entities)
    QUALITY }o--o| ACTIVITY : Qualifies
    QUALITY }o--o| OUTPUT : Qualifies
    QUALITY }o--o| PERSONA : Qualifies
    QUALITY }o--o| TOOL_FUNCTION : Qualifies
    QUALITY }o--o| STEP : Qualifies
    QUALITY }o--o| PROCESS : Qualifies
```