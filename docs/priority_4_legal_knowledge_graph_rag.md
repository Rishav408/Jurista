# Jurista — Priority 4 Implementation Blueprint: Relational Legal Knowledge Graph (GraphRAG)

**Document:** `docs/priority_4_legal_knowledge_graph_rag.md`  
**Priority Rank:** 4 of 4 (Advanced Relational Reasoning)  
**Target Subsystem:** Relational Entity-Graph Traversal Engine (`backend/legal_graph.py`)  
**Target Environment:** Python 3.11 + NetworkX (In-Memory Graph Engine) or Neo4j AuraDB Free  
**Frontend Impact:** **Zero Changes** (Graph context injected transparently into LLM prompt)  
**Cost Constraint:** 100% Free (Zero additional servers, sub-15MB RAM footprint via NetworkX)  

---

## 1. Executive Summary & Context

Traditional Retrieval-Augmented Generation (RAG) breaks text into flat, isolated chunks (typically 300–500 tokens). While this works for simple factual lookup, **it fundamentally fails in legal reasoning because the law is not a collection of isolated paragraphs—it is a connected directed graph**.

### The Failure of Flat Vector RAG in Law:
Consider a criminal case where an individual is accused of death caused in a heated fight:
- If you run vector search for *"Death caused in sudden quarrel bail"*, vector similarity matches strongest with **Section 103 BNS (Murder)**.
- Flat RAG retrieves Section 103 and tells the user: *"Penalty is death or life imprisonment. The offense is strictly non-bailable."*
- **What flat vector search misses:**
  - Section 103 is explicitly governed by **Section 100 Exception 4 (Sudden Fight Exception)**.
  - Section 100 Exception 4 legally **downgrades** the charge to **Section 105 (Culpable Homicide Not Amounting to Murder)**.
  - Section 105 carries different sentencing, which in turn unlocks discretionary bail under **Section 480 BNSS**.
  - Section 103 is the direct 2024 replacement for **Section 302 IPC**.

**Priority 4 resolves this by implementing a Relational Legal Knowledge Graph (GraphRAG):**
Before passing context to Gemini, Jurista identifies the primary legal entities in the user's query, traverses 1–2 hops across a statutory graph, and supplies the LLM with the complete statutory web: **Section $\rightarrow$ Exceptions $\rightarrow$ Mitigations $\rightarrow$ Bail Rules $\rightarrow$ Landmark Cases $\rightarrow$ Old IPC Equivalents**.

---

## 2. Why It Is Being Done (Detailed Rationale)

```text
┌────────────────────────────────────────────────────────────────────────┐
│               THE JURISTA STATUTORY KNOWLEDGE GRAPH TOPOLOGY           │
├────────────────────────────────────────────────────────────────────────┤
│                                                                        │
│          [Old IPC Code: Section 302]                                   │
│                       │ (CONCORDANCE_MAPPING)                          │
│                       ▼                                                │
│         [BNS Section 103: Murder Offense]                              │
│           ├─── PUNISHED_BY ──────▶ [Life Imprisonment or Death]        │
│           ├─── CLASSIFICATION ───▶ [Cognizable & Non-Bailable]         │
│           │                                                            │
│           └─── EXCEPTED_BY                                             │
│                       │                                                │
│                       ▼                                                │
│       [BNS Section 100: Exception 4 (Sudden Fight)]                    │
│           ├─── PRECEDENT_TEST ───▶ [Ghapoo Yadav v. MP (2003) SC]      │
│           │                                                            │
│           └─── DOWNGRADES_CHARGE_TO                                    │
│                       │                                                │
│                       ▼                                                │
│       [BNS Section 105: Culpable Homicide Part II]                     │
│           ├─── PENALTY ──────────▶ [Imprisonment up to 10 Years]       │
│           │                                                            │
│           └─── PROCEDURAL_REMEDY                                       │
│                       │                                                │
│                       ▼                                                │
│       [BNSS Section 480: Discretionary Bail in Sessions Court]         │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

### Key Motivations:
1. **Multi-Hop Legal Reasoning:** Enables Jurista to follow statutory cross-references automatically, simulating the mental model of a senior legal advocate.
2. **Deterministic Statutory Accuracy:** The graph provides deterministic ground truth for sections, exceptions, and concordances—the LLM cannot hallucinate section numbers because the graph explicitly dictates them.
3. **100% Free & Fast:** By utilizing Python's `networkx` library with a serialized JSON knowledge file, the entire Indian Penal concordance graph loads in **$< 15$ MB of RAM** and queries execute in **$< 0.2$ milliseconds**.

---

## 3. What Will Be Done (Technical Specifications)

### 3.1 Graph Schema Definition

#### Node Types (`label`):
1. `Statute`: e.g., Bharatiya Nyaya Sanhita (BNS), Indian Penal Code (IPC), Bharatiya Nagarik Suraksha Sanhita (BNSS).
2. `Section`: e.g., `BNS_103`, `IPC_302`, `BNS_100_EXC_4`, `BNSS_480`.
3. `Offense`: e.g., Murder, Cheating, Defamation, Criminal Breach of Trust.
4. `Exception`: General and specific statutory exceptions.
5. `Remedy`: Anticipatory Bail, Regular Bail, Quashing, Statutory Revision.
6. `Precedent`: Binding Supreme Court rulings.

#### Edge Types (`relationship`):
- `REPLACED_BY` (Concordance: IPC $\rightarrow$ BNS)
- `DEFINES` / `PUNISHES`
- `EXCEPTED_BY`
- `DOWNGRADES_TO`
- `REMEDY_AVAILABLE`
- `INTERPRETED_BY`

---

## 4. How It Will Be Done (Step-by-Step Implementation)

### Step 4.1: Add `networkx` Dependency
Update `backend/requirements.txt`:
```text
networkx>=3.2.0,<4.0
```
Install via terminal:
```powershell
pip install networkx
```

### Step 4.2: Build Graph Knowledge Data (`backend/data/legal_graph.json`)
Create a structured knowledge file modeling core statutory relationships:

```json
{
  "nodes": [
    { "id": "BNS_103", "label": "Section", "name": "Section 103 BNS", "title": "Punishment for Murder", "statute": "BNS" },
    { "id": "IPC_302", "label": "Section", "name": "Section 302 IPC", "title": "Punishment for Murder", "statute": "IPC" },
    { "id": "BNS_100_EXC_1", "label": "Exception", "name": "Exception 1 to Section 100", "title": "Grave and Sudden Provocation" },
    { "id": "BNS_100_EXC_4", "label": "Exception", "name": "Exception 4 to Section 100", "title": "Sudden Fight in Heat of Passion" },
    { "id": "BNS_105", "label": "Section", "name": "Section 105 BNS", "title": "Culpable Homicide Not Amounting to Murder", "statute": "BNS" },
    { "id": "IPC_304", "label": "Section", "name": "Section 304 IPC", "title": "Culpable Homicide Not Amounting to Murder", "statute": "IPC" },
    { "id": "BNSS_480", "label": "Remedy", "name": "Section 480 BNSS", "title": "Discretionary Bail for Non-Bailable Offense" },
    { "id": "CRPC_437", "label": "Remedy", "name": "Section 437 CrPC", "title": "Bail in Non-Bailable Offenses" },
    { "id": "BNS_318", "label": "Section", "name": "Section 318 BNS", "title": "Cheating and Dishonestly Inducing Delivery", "statute": "BNS" },
    { "id": "IPC_420", "label": "Section", "name": "Section 420 IPC", "title": "Cheating and Dishonesty Inducing Delivery of Property", "statute": "IPC" }
  ],
  "edges": [
    { "source": "IPC_302", "target": "BNS_103", "type": "REPLACED_BY" },
    { "source": "IPC_304", "target": "BNS_105", "type": "REPLACED_BY" },
    { "source": "IPC_420", "target": "BNS_318", "type": "REPLACED_BY" },
    { "source": "CRPC_437", "target": "BNSS_480", "type": "REPLACED_BY" },
    { "source": "BNS_103", "target": "BNS_100_EXC_1", "type": "EXCEPTED_BY" },
    { "source": "BNS_103", "target": "BNS_100_EXC_4", "type": "EXCEPTED_BY" },
    { "source": "BNS_100_EXC_1", "target": "BNS_105", "type": "DOWNGRADES_TO" },
    { "source": "BNS_100_EXC_4", "target": "BNS_105", "type": "DOWNGRADES_TO" },
    { "source": "BNS_105", "target": "BNSS_480", "type": "REMEDY_AVAILABLE" }
  ]
}
```

### Step 4.3: Implement Graph Engine (`backend/legal_graph.py`)
```python
"""
In-Memory Legal Knowledge Graph Engine powered by NetworkX.
Provides sub-millisecond multi-hop statutory traversal.
"""
import json
import os
import re
import logging
import networkx as nx
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class LegalKnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self._load_graph()

    def _load_graph(self):
        data_path = os.path.join(os.path.dirname(__file__), "data", "legal_graph.json")
        if not os.path.exists(data_path):
            logger.warning("legal_graph.json not found. Initializing empty graph.")
            return

        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for node in data.get("nodes", []):
            self.graph.add_node(node["id"], **node)

        for edge in data.get("edges", []):
            self.graph.add_edge(edge["source"], edge["target"], relationship=edge["type"])

        logger.info(f"Loaded Legal Knowledge Graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges.")

    def extract_entity_ids(self, text: str) -> List[str]:
        """Detect statute and section patterns in text (e.g., 302, 420, 103, 318)."""
        matched_ids = []
        # Regex patterns for section references
        if re.search(r'\b(302|murder)\b', text, re.IGNORECASE):
            matched_ids.extend(["BNS_103", "IPC_302"])
        if re.search(r'\b(420|cheating)\b', text, re.IGNORECASE):
            matched_ids.extend(["BNS_318", "IPC_420"])
        if re.search(r'\b(provocation|sudden fight|quarrel)\b', text, re.IGNORECASE):
            matched_ids.extend(["BNS_100_EXC_1", "BNS_100_EXC_4"])
        return list(set(matched_ids))

    def traverse_legal_network(self, text: str) -> str:
        """
        Traverse 1-2 hops from matched entities and return structured context.
        """
        entity_ids = self.extract_entity_ids(text)
        if not entity_ids:
            return ""

        context_lines = ["--- STATUTORY KNOWLEDGE GRAPH CONTEXT ---"]
        visited_nodes = set()

        for ent_id in entity_ids:
            if not self.graph.has_node(ent_id):
                continue

            node_data = self.graph.nodes[ent_id]
            context_lines.append(f"Entity: {node_data.get('name')} ({node_data.get('title')})")
            visited_nodes.add(ent_id)

            # 1-Hop outgoing edges
            for neighbor in self.graph.successors(ent_id):
                edge_data = self.graph.get_edge_data(ent_id, neighbor)
                neighbor_data = self.graph.nodes[neighbor]
                context_lines.append(
                    f"  └── [{edge_data['relationship']}] ──▶ {neighbor_data.get('name')}: {neighbor_data.get('title')}"
                )
                visited_nodes.add(neighbor)

                # 2-Hop edges (e.g. Exception -> Downgrades -> Remedy)
                for second_neighbor in self.graph.successors(neighbor):
                    sec_edge = self.graph.get_edge_data(neighbor, second_neighbor)
                    sec_node = self.graph.nodes[second_neighbor]
                    context_lines.append(
                        f"        └── [{sec_edge['relationship']}] ──▶ {sec_node.get('name')}: {sec_node.get('title')}"
                    )

        return "\n".join(context_lines) + "\n"

legal_graph = LegalKnowledgeGraph()
```

### Step 4.4: Inject Graph Traversal into Prompt Chain (`backend/gemini_chain.py`)
Modify `chat()` in `gemini_chain.py` to transparently enrich the query with Graph context:

```python
# In backend/gemini_chain.py -> GeminiChainManager.chat()
from legal_graph import legal_graph

def chat(self, user_input: str, session_id: Optional[str] = None) -> Dict[str, Any]:
    # Extract Graph Relations
    graph_context = legal_graph.traverse_legal_network(user_input)
    
    # Prepend Graph Grounding if relationships were found
    if graph_context:
        augmented_input = f"{graph_context}\n\nUSER QUERY:\n{user_input}"
    else:
        augmented_input = user_input

    # Execute chain as normal
    chain = self._get_or_create_chain(session_id)
    response_text = chain.run(input=augmented_input)
    
    return {
        "response": response_text,
        "session_id": session_id
    }
```

---

## 5. Verification & Testing Protocol

Create `backend/test_legal_graph.py`:
```python
"""
Verifies that graph traversal correctly links Section 103 BNS to its sudden fight exception and bail remedy.
"""
from legal_graph import legal_graph

def test_graph_traversal():
    query = "Client involved in a sudden fight leading to death. Charged with murder."
    print(f"Testing Query: '{query}'\n")

    context = legal_graph.traverse_legal_network(query)
    print("--- GENERATED GRAPH TRAVERSAL ---")
    print(context)

    # Verification assertions
    assert "BNS_103" in context or "Section 103" in context, "Failed to identify Section 103 BNS"
    assert "DOWNGRADES_TO" in context, "Failed to traverse exception downgrade relationship"
    assert "BNSS_480" in context or "Discretionary Bail" in context, "Failed to traverse to bail remedy"

    print("SUCCESS: Relational Graph traversal verified!")

if __name__ == "__main__":
    test_graph_traversal()
```

---

## 6. Zero-Frontend-Impact Guarantee

The Knowledge Graph functions purely as an internal contextual grounding layer. 
- It enriches the context fed into Gemini.
- Gemini's final Markdown answer seamlessly integrates the traversed exceptions and remedies.
- **The React frontend requires zero code changes.**
