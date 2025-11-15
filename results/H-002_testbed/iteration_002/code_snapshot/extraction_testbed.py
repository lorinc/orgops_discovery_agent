"""
H-002 Extraction Testbed: Human-in-the-Loop Development

Purpose:
- Iterative development of knowledge extraction with visual validation
- Chat interface (33%) + Graph visualization (66%)
- Audit trail for each iteration (code, conversations, models)

Layout:
┌─────────────────────────────────────────────────────────────┐
│  H-002 Knowledge Extraction Testbed                         │
├──────────────────┬──────────────────────────────────────────┤
│  Chat (33%)      │  Graph Visualization (66%)               │
│                  │                                           │
│  [User Input]    │  [Interactive Graph]                     │
│  [Agent Response]│  - Nodes: Entities                       │
│  [Model State]   │  - Edges: Relationships                  │
│                  │  - Quality indicators                    │
│                  │                                           │
│  [Extract Button]│  [Layout Controls]                       │
│  [Clear]         │  [Export]                                │
└──────────────────┴──────────────────────────────────────────┘

Audit Trail:
- results/H-002_testbed/iteration_NNN/
  - conversation.json
  - model_state.json
  - extraction_code.py
  - graph_visualization.png
  - verbose_log.txt
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import streamlit as st
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

# DSPy and extraction
import dspy
from src.config.dspy_config import configure_vertexai_lm
from src.modules.basic_extractor import extract_from_text

# Graph visualization
try:
    from st_link_analysis import st_link_analysis
    from src.testbed.graph_converter import basic_graph_to_cytoscape, get_node_styles, get_edge_styles
    GRAPH_VIZ_AVAILABLE = True
except ImportError:
    GRAPH_VIZ_AVAILABLE = False

# Page config
st.set_page_config(
    page_title="H-002 Extraction Testbed",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_model" not in st.session_state:
    st.session_state.current_model = {
        "outputs": [],
        "personas": [],
        "tool_functions": [],
        "steps": [],
        "processes": [],
        "activities": [],
        "qualities": [],
        "depends_on_relationships": []
    }
if "iteration_count" not in st.session_state:
    # Load iteration count from disk
    audit_base = Path("results/H-002_testbed")
    if audit_base.exists():
        existing_iterations = list(audit_base.glob("iteration_*"))
        if existing_iterations:
            # Find highest iteration number
            max_iter = 0
            for it_dir in existing_iterations:
                try:
                    iter_num = int(it_dir.name.split("_")[-1])
                    max_iter = max(max_iter, iter_num)
                except ValueError:
                    pass
            st.session_state.iteration_count = max_iter
        else:
            st.session_state.iteration_count = 0
    else:
        st.session_state.iteration_count = 0
if "audit_trail" not in st.session_state:
    st.session_state.audit_trail = []
if "llm_client" not in st.session_state:
    # Initialize LLM client once
    try:
        st.session_state.llm_client = configure_vertexai_lm(
            temperature=0.7,
            max_tokens=2000
        )
        st.session_state.llm_initialized = True
    except Exception as e:
        st.session_state.llm_initialized = False
        st.session_state.llm_error = str(e)

# Configure DSPy settings in main thread (not in session state init)
if st.session_state.get("llm_initialized", False) and st.session_state.get("llm_client"):
    try:
        dspy.settings.configure(lm=st.session_state.llm_client)
    except RuntimeError as e:
        # Settings already configured by another thread, ignore
        if "can only be changed by the thread" not in str(e):
            raise
    except Exception as e:
        # Other errors should be raised
        st.error(f"Failed to configure DSPy: {e}")

# Title
st.title("🧪 H-002 Knowledge Extraction Testbed")
st.caption("Human-in-the-Loop Development: Chat + Graph Visualization + Audit Trail")

# LLM Status indicator
if st.session_state.get("llm_initialized", False):
    st.success("✅ LLM Initialized (Gemini 2.5 Flash)")
else:
    st.error(f"❌ LLM Not Initialized: {st.session_state.get('llm_error', 'Unknown error')}")

# Create two columns: Chat (33%) and Graph (66%)
col_chat, col_graph = st.columns([1, 2])

# ============================================================================
# LEFT COLUMN: Chat Interface (33%)
# ============================================================================
with col_chat:
    st.subheader("💬 Chat Interface")
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "user":
                st.markdown(f"**👤 User:** {content}")
            elif role == "agent":
                st.markdown(f"**🤖 Agent:** {content}")
            elif role == "system":
                st.info(f"**⚙️ System:** {content}")
    
    # User input
    st.markdown("---")
    user_input = st.text_area(
        "Enter text to extract:",
        height=100,
        placeholder="Example: Marketing creates campaign forecasts in HubSpot..."
    )
    
    # Action buttons
    col_extract, col_clear = st.columns(2)
    
    with col_extract:
        if st.button("🔍 Extract", type="primary", use_container_width=True):
            if user_input.strip():
                # Check LLM initialization
                if not st.session_state.get("llm_initialized", False):
                    st.error(f"❌ LLM not initialized: {st.session_state.get('llm_error', 'Unknown error')}")
                else:
                    # Add user message to chat
                    st.session_state.chat_history.append({
                        "role": "user",
                        "content": user_input,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    # Call extraction module
                    try:
                        with st.spinner("🔍 Extracting entities..."):
                            # Enable verbose logging
                            import logging
                            logging.basicConfig(level=logging.INFO)
                            
                            extracted = extract_from_text(user_input, st.session_state.llm_client)
                            
                            # Log extraction details for debugging
                            if st.session_state.get("verbose_mode", False):
                                st.session_state.chat_history.append({
                                    "role": "system",
                                    "content": f"🔍 DEBUG: Extracted raw data:\n```json\n{json.dumps(extracted, indent=2)}\n```",
                                    "timestamp": datetime.now().isoformat()
                                })
                            
                            # Merge extracted entities into current model
                            st.session_state.current_model["personas"].extend(extracted.get("personas", []))
                            st.session_state.current_model["tool_functions"].extend(extracted.get("tool_functions", []))
                            st.session_state.current_model["outputs"].extend(extracted.get("outputs", []))
                            st.session_state.current_model["activities"].extend(extracted.get("activities", []))
                            st.session_state.current_model["qualities"].extend(extracted.get("qualities", []))
                            
                            # Add system message
                            entity_count = (
                                len(extracted.get("personas", [])) +
                                len(extracted.get("tool_functions", [])) +
                                len(extracted.get("outputs", [])) +
                                len(extracted.get("activities", [])) +
                                len(extracted.get("qualities", []))
                            )
                            
                            # Build detailed message
                            parts = []
                            if extracted.get("personas"):
                                parts.append(f"{len(extracted.get('personas', []))} personas")
                            if extracted.get("activities"):
                                parts.append(f"{len(extracted.get('activities', []))} activities")
                            if extracted.get("outputs"):
                                parts.append(f"{len(extracted.get('outputs', []))} outputs")
                            if extracted.get("tool_functions"):
                                parts.append(f"{len(extracted.get('tool_functions', []))} tools")
                            if extracted.get("qualities"):
                                parts.append(f"{len(extracted.get('qualities', []))} quality issues")
                            
                            st.session_state.chat_history.append({
                                "role": "system",
                                "content": f"✅ Extracted {entity_count} entities: {', '.join(parts)}",
                                "timestamp": datetime.now().isoformat()
                            })
                    except Exception as e:
                        import traceback
                        error_details = traceback.format_exc()
                        st.session_state.chat_history.append({
                            "role": "system",
                            "content": f"❌ Extraction error: {str(e)}\n\n```\n{error_details}\n```",
                            "timestamp": datetime.now().isoformat()
                        })
                        st.error(f"Extraction failed: {str(e)}")
                    
                st.rerun()
    
    with col_clear:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.current_model = {
                "outputs": [],
                "personas": [],
                "tool_functions": [],
                "steps": [],
                "processes": [],
                "activities": [],
                "qualities": [],
                "depends_on_relationships": []
            }
            st.rerun()
    
    # Model state display
    st.markdown("---")
    st.subheader("📊 Current Model State")
    
    # Entity counts
    model = st.session_state.current_model
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Outputs", len(model.get("outputs", [])))
        st.metric("Personas", len(model.get("personas", [])))
    with col2:
        st.metric("Activities", len(model.get("activities", [])))
        st.metric("Tools", len(model.get("tool_functions", [])))
    with col3:
        st.metric("Quality Issues", len(model.get("qualities", [])))
        st.metric("Processes", len(model.get("processes", [])))
    
    # Show JSON (collapsible)
    with st.expander("View Model JSON"):
        st.json(st.session_state.current_model)

# ============================================================================
# RIGHT COLUMN: Graph Visualization (66%)
# ============================================================================
with col_graph:
    st.subheader("🔗 Graph Visualization")
    
    # Check if model has entities
    model = st.session_state.current_model
    total_entities = (
        len(model.get("outputs", [])) +
        len(model.get("personas", [])) +
        len(model.get("activities", [])) +
        len(model.get("tool_functions", [])) +
        len(model.get("qualities", []))
    )
    
    if total_entities == 0:
        st.info("👈 Enter text in the chat to extract entities and visualize the graph.")
        st.markdown("""
        **Quick Start Examples:**
        
        1. **Simple extraction:**
           - "Marketing creates campaign forecasts in HubSpot"
        
        2. **With dependencies:**
           - "Sales uses those forecasts to build pipeline projections in Salesforce"
        
        3. **With quality issues:**
           - "The data is stale and the integration keeps breaking"
        """)
    else:
        # Render graph visualization
        if GRAPH_VIZ_AVAILABLE:
            try:
                # Convert model to Cytoscape format
                graph_data = basic_graph_to_cytoscape(model)
                
                # Get styles
                node_styles = get_node_styles()
                edge_styles = get_edge_styles()
                
                # Render interactive graph
                selected = st_link_analysis(
                    graph_data,
                    layout="cose",  # Force-directed layout
                    node_styles=node_styles,
                    edge_styles=edge_styles,
                    height=600,
                    key="graph_viz"
                )
                
                # Show selection details
                if selected:
                    st.markdown("---")
                    st.markdown("### 🎯 Selected Node")
                    st.json(selected)
                    
            except Exception as e:
                st.error(f"Graph visualization error: {str(e)}")
                st.markdown("### Entities (fallback view):")
                
                if model.get("personas"):
                    st.markdown("**👥 Personas:**")
                    for p in model.get("personas", []):
                        st.markdown(f"- {p.get('name', 'Unknown')}")
                
                if model.get("activities"):
                    st.markdown("**⚙️ Activities:**")
                    for a in model.get("activities", []):
                        st.markdown(f"- {a.get('name', 'Unknown')}")
                
                if model.get("outputs"):
                    st.markdown("**📄 Outputs:**")
                    for o in model.get("outputs", []):
                        st.markdown(f"- {o.get('name', 'Unknown')}")
                
                if model.get("tool_functions"):
                    st.markdown("**🔧 Tools:**")
                    for t in model.get("tool_functions", []):
                        st.markdown(f"- {t.get('name', 'Unknown')}")
                
                if model.get("qualities"):
                    st.markdown("**⚠️ Quality Issues:**")
                    for q in model.get("qualities", []):
                        st.markdown(f"- {q.get('name', 'Unknown')}: {q.get('description', '')}")
        else:
            st.warning("⚠️ st-link-analysis not installed. Install with: `pip install st-link-analysis`")
            st.markdown("### Entities (text view):")
            
            if model.get("personas"):
                st.markdown("**👥 Personas:**")
                for p in model.get("personas", []):
                    st.markdown(f"- {p.get('name', 'Unknown')}")
            
            if model.get("activities"):
                st.markdown("**⚙️ Activities:**")
                for a in model.get("activities", []):
                    st.markdown(f"- {a.get('name', 'Unknown')}")
            
            if model.get("outputs"):
                st.markdown("**📄 Outputs:**")
                for o in model.get("outputs", []):
                    st.markdown(f"- {o.get('name', 'Unknown')}")
            
            if model.get("tool_functions"):
                st.markdown("**🔧 Tools:**")
                for t in model.get("tool_functions", []):
                    st.markdown(f"- {t.get('name', 'Unknown')}")
            
            if model.get("qualities"):
                st.markdown("**⚠️ Quality Issues:**")
                for q in model.get("qualities", []):
                    st.markdown(f"- {q.get('name', 'Unknown')}: {q.get('description', '')}")

# ============================================================================
# BOTTOM: Audit Trail Controls
# ============================================================================
st.markdown("---")
st.subheader("📝 Audit Trail")

col_save, col_export, col_view = st.columns(3)

with col_save:
    if st.button("💾 Save Iteration", use_container_width=True):
        # Increment iteration counter
        if "iteration_count" not in st.session_state:
            st.session_state.iteration_count = 0
        st.session_state.iteration_count += 1
        iteration_num = st.session_state.iteration_count
        
        # Create directory
        audit_dir = Path(f"results/H-002_testbed/iteration_{iteration_num:03d}")
        audit_dir.mkdir(parents=True, exist_ok=True)
        
        # Save conversation
        with open(audit_dir / "conversation.json", "w") as f:
            json.dump(st.session_state.chat_history, f, indent=2)
        
        # Save model state
        with open(audit_dir / "model_state.json", "w") as f:
            json.dump(st.session_state.current_model, f, indent=2)
        
        # Save complete code snapshot for rollback
        code_snapshot_dir = audit_dir / "code_snapshot"
        code_snapshot_dir.mkdir(exist_ok=True)
        
        import shutil
        
        # Copy extraction module
        shutil.copy2(
            "src/modules/basic_extractor.py",
            code_snapshot_dir / "basic_extractor.py"
        )
        
        # Copy graph converter
        shutil.copy2(
            "src/testbed/graph_converter.py",
            code_snapshot_dir / "graph_converter.py"
        )
        
        # Copy testbed app
        shutil.copy2(
            "src/testbed/extraction_testbed.py",
            code_snapshot_dir / "extraction_testbed.py"
        )
        
        # Save metadata
        metadata = {
            "iteration": iteration_num,
            "timestamp": datetime.now().isoformat(),
            "entity_counts": {
                "outputs": len(model.get("outputs", [])),
                "personas": len(model.get("personas", [])),
                "activities": len(model.get("activities", [])),
                "tool_functions": len(model.get("tool_functions", [])),
                "qualities": len(model.get("qualities", [])),
                "steps": len(model.get("steps", [])),
                "processes": len(model.get("processes", []))
            },
            "code_files": [
                "code_snapshot/basic_extractor.py",
                "code_snapshot/graph_converter.py",
                "code_snapshot/extraction_testbed.py"
            ],
            "rollback_instructions": f"To rollback to iteration {iteration_num}: cp results/H-002_testbed/iteration_{iteration_num:03d}/code_snapshot/* src/modules/ && cp results/H-002_testbed/iteration_{iteration_num:03d}/code_snapshot/graph_converter.py src/testbed/ && cp results/H-002_testbed/iteration_{iteration_num:03d}/code_snapshot/extraction_testbed.py src/testbed/"
        }
        with open(audit_dir / "metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Create rollback script
        rollback_script = f"""#!/bin/bash
# Rollback to iteration {iteration_num}
# Generated: {datetime.now().isoformat()}

echo "🔄 Rolling back to iteration {iteration_num}..."

cp results/H-002_testbed/iteration_{iteration_num:03d}/code_snapshot/basic_extractor.py src/modules/
cp results/H-002_testbed/iteration_{iteration_num:03d}/code_snapshot/graph_converter.py src/testbed/
cp results/H-002_testbed/iteration_{iteration_num:03d}/code_snapshot/extraction_testbed.py src/testbed/

echo "✅ Rollback complete. Restart testbed to apply changes."
"""
        with open(audit_dir / "rollback.sh", "w") as f:
            f.write(rollback_script)
        
        # Make rollback script executable
        import os
        os.chmod(audit_dir / "rollback.sh", 0o755)
        
        st.success(f"✅ Saved iteration {iteration_num} to {audit_dir}")
        st.info(f"💡 To rollback: `bash {audit_dir}/rollback.sh`")

with col_export:
    if st.button("📤 Export Model", use_container_width=True):
        st.download_button(
            label="Download JSON",
            data=json.dumps(st.session_state.current_model, indent=2),
            file_name=f"model_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

with col_view:
    if st.button("📂 View Iterations", use_container_width=True):
        st.session_state.show_iterations = not st.session_state.get("show_iterations", False)

# Show iteration browser if toggled
if st.session_state.get("show_iterations", False):
    st.markdown("---")
    st.subheader("📂 Iteration Browser")
    
    audit_base = Path("results/H-002_testbed")
    if audit_base.exists():
        iterations = sorted(audit_base.glob("iteration_*"), reverse=True)
        if iterations:
            for it_dir in iterations[:10]:  # Show last 10
                with st.expander(f"🔖 {it_dir.name}"):
                    # Load metadata
                    metadata_file = it_dir / "metadata.json"
                    if metadata_file.exists():
                        with open(metadata_file) as f:
                            metadata = json.load(f)
                        
                        col_info, col_action = st.columns([2, 1])
                        
                        with col_info:
                            st.markdown(f"**Timestamp:** {metadata.get('timestamp', 'Unknown')}")
                            st.markdown(f"**Entities:** {sum(metadata.get('entity_counts', {}).values())} total")
                            
                            counts = metadata.get('entity_counts', {})
                            st.markdown(f"- Personas: {counts.get('personas', 0)}, Activities: {counts.get('activities', 0)}, Outputs: {counts.get('outputs', 0)}, Tools: {counts.get('tool_functions', 0)}, Quality: {counts.get('qualities', 0)}")
                        
                        with col_action:
                            rollback_script = it_dir / "rollback.sh"
                            if rollback_script.exists():
                                st.markdown(f"```bash\nbash {rollback_script}\n```")
                                st.caption("Copy and run in terminal to rollback")
                    else:
                        st.warning("Metadata not found")
        else:
            st.info("No iterations saved yet")
    else:
        st.info("No iterations saved yet")

# ============================================================================
# SIDEBAR: Configuration & Help
# ============================================================================
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.markdown("### Extraction Settings")
    extraction_mode = st.selectbox(
        "Mode",
        ["Basic (no closure)", "With mandatory closure", "Full (with QUALITY)"]
    )
    
    st.session_state.verbose_mode = st.checkbox(
        "Verbose logging",
        value=st.session_state.get("verbose_mode", False),
        help="Show detailed extraction debug info in chat"
    )
    
    st.markdown("### Visualization Settings")
    layout_algorithm = st.selectbox(
        "Layout",
        ["cose (force-directed)", "breadthfirst", "circle", "grid"]
    )
    
    st.markdown("---")
    st.markdown("### 📖 Help")
    st.markdown("""
    **Workflow:**
    1. Enter text describing organizational facts
    2. Click "Extract" to process
    3. Validate graph visualization
    4. Save iteration to audit trail
    5. Increase complexity gradually
    
    **Complexity Progression:**
    - ✅ Basic entities (Persona, Activity, Output, Tool)
    - ⏳ Mandatory closure (synthetic STEP/PROCESS)
    - ⏳ Multi-step extraction (entity matching)
    - ⏳ Meta-talk filtering
    - ⏳ QUALITY entities with traceability
    - ⏳ DEPENDS_ON relationships
    """)
    
    st.markdown("---")
    st.caption(f"Iteration: {st.session_state.iteration_count}")
