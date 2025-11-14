# Operational Dependency Graph — Canonical Model

**Principle:** Canonical vocabulary only. Every operational fact maps to an entity, relationship, or quality instance. **No implicit nulls allowed**.

**Canonical Entities:** $\text{OUTPUT}$, $\text{PERSONA}$, $\text{TOOL\_FUNCTION}$, $\text{ACTIVITY}$, $\text{STEP}$, $\text{PROCESS}$, $\text{QUALITY}$.

## 1. Entity Definitions (Universal Attributes)

All seven canonical entities share the following mandatory attributes:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| $\text{PK, id}$ | $\text{str}$ | Primary Key. |
| $\text{name}$ | $\text{str}$ | Display name. |
| $\text{exists}$ | $\text{bool}$ | True if present/active; False if intended but missing/inactive. |
| $\text{is\_synthetic}$ | $\text{bool}$ | **True** if created by the model as a placeholder (e.g., to close a mandatory relationship). **False** if discovered from reality. |
| $\text{quality\_dimensions}$ | $\text{list[FK} \to \text{QUALITY]}$ | **Optional** list of associated Quality entities (relaxed from v4 Rule 1). |

---

## 2. QUALITY Entity (Traceability and Typing)

The $\text{QUALITY}$ entity is the only entity that contains non-operational metadata to support conversational traceability and type resolution for flexible Foreign Keys (FKs).

| Attribute | Type | Description |
| :--- | :--- | :--- |
| $\text{quality\_id}$ | $\text{PK, str}$ | Primary Key. |
| $\text{target\_entity\_id}$ | $\text{str}$ | ID of the entity being qualified. |
| $\text{target\_entity\_type}$ | $\text{enum}$ (Entity Type) | **Required for FK Resolution** (e.g., $\text{OUTPUT}$, $\text{PERSONA}$, etc.). |
| $\text{metric\_type}$ | $\text{enum: numeric|boolean|categorical}$ | Type of value. |
| $\text{value}$ | $\text{float|bool|str}$ | The current measured or asserted value. |
| $\text{source\_confidence}$ | $\text{enum: Direct|Implied|Inferred|null}$ | Highest confidence level associated with the current $\text{value}$. |
| $\text{derivation\_journal}$ | $\text{JSON List}$ | Complete history of assertions/inferences leading to the current $\text{value}$. |

---

## 3. ACTIVITY and Process Structure (Mandatory Closure)

The $\text{ACTIVITY}$ entity and its process links enforce a strict, mandatory structure. Placeholders must be used if real-world data is missing.

| Relationship/Attribute | Cardinality | Entity (FK Type) | Integrity/Placeholder Rule |
| :--- | :--- | :--- | :--- |
| $\text{PRODUCES}$ | **1:1 (Mandatory)** | $\text{OUTPUT}$ (single FK) | Every $\text{ACTIVITY}$ produces exactly one $\text{OUTPUT}$. |
| $\text{PERFORMED\_BY}$ | **1:1 (Mandatory)** | $\text{PERSONA}$ (single FK) | Every $\text{ACTIVITY}$ has exactly one performer. Use a synthetic $\text{PERSONA}$ if absent. |
| $\text{USES\_TOOL}$ | **1:1 (Mandatory)** | $\text{TOOL\_FUNCTION}$ (single FK) | Every $\text{ACTIVITY}$ must link to one $\text{TOOL\_FUNCTION}$. Use a synthetic $\text{TOOL\_FUNCTION}$ if absent. |
| $\text{DEPENDS\_ON}$ | **n:m (Optional)** | $\text{OUTPUT}$ (list of FKs) | Accepts **n** upstream $\text{OUTPUT}$ dependencies. |
| $\text{EXECUTES}$ | **n:1 (Mandatory)** | $\text{STEP}$ (single FK) | Every $\text{ACTIVITY}$ executes one $\text{STEP}$. Use a synthetic $\text{STEP}$ if absent. |
| $\text{PART\_OF}$ ($\text{STEP}$ attribute) | **n:1 (Mandatory)** | $\text{PROCESS}$ (single FK) | Every $\text{STEP}$ must belong to one $\text{PROCESS}$. Use a synthetic $\text{PROCESS}$ if absent. |

---

## 4. Relationships (Defined Structure)

All relationships are directional, explicit, and carry the mandatory $\text{exists}$ ($\text{bool}$) flag.

| Name | From | To | Cardinality | Direction | Specific Attributes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| $\text{DEPENDS\_ON}$ | $\text{ACTIVITY}$ | $\text{OUTPUT}$ | n:m | $\to$ | $\text{propagation\_factor}$ ($\text{float 0–1}$) |
| $\text{KIND\_OF}$ | $\text{any entity}$ | $\text{any entity}$ | n:1 | $\to$ | $\text{None}$ (Used for taxonomy/subtypes). |
| $\text{PRODUCES}$ | $\text{ACTIVITY}$ | $\text{OUTPUT}$ | 1:1 | $\to$ | $\text{None}$. |
| $\text{PERFORMED\_BY}$ | $\text{ACTIVITY}$ | $\text{PERSONA}$ | 1:1 | $\to$ | $\text{None}$. |
| $\text{USES\_TOOL}$ | $\text{ACTIVITY}$ | $\text{TOOL\_FUNCTION}$ | 1:1 | $\to$ | $\text{None}$. |
| $\text{EXECUTES}$ | $\text{ACTIVITY}$ | $\text{STEP}$ | n:1 | $\to$ | $\text{None}$. |
| $\text{PART\_OF}$ | $\text{STEP}$ | $\text{PROCESS}$ | n:1 | $\to$ | $\text{None}$. |

---

## 5. Model Closure and Placeholder Protocol

1.  **Strict Closure:** No concept exists outside the seven canonical entities.
2.  **Mandatory Links:** Every $\text{ACTIVITY}$ must link to a $\text{PERSONA}$, a $\text{TOOL\_FUNCTION}$, and a $\text{STEP}$. The $\text{STEP}$ must link to a $\text{PROCESS}$.
3.  **Placeholder Use:** If a mandatory entity is absent, a synthetic entity must be instantiated with $\text{is\_synthetic}=\text{True}$.
4.  **Absence Flagging:** The relationship instance linking the $\text{ACTIVITY}$ to the synthetic entity must carry $\text{exists}=\text{false}$ to signal the missing operational link/resource.