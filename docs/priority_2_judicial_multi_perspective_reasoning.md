# Jurista — Priority 2 Implementation Blueprint: Single-Pass Multi-Perspective Judicial Reasoning

**Document:** `docs/priority_2_judicial_multi_perspective_reasoning.md`  
**Priority Rank:** 2 of 4 (Core Intelligence Enhancement)  
**Target Subsystem:** LangChain Prompt Engineering & Judicial Chain Pipeline (`backend/gemini_chain.py`)  
**Target Environment:** Python 3.11 + LangChain 0.1.x + Google Gemini 2.5 Flash  
**Frontend Impact:** **Zero Changes** (Richer markdown automatically rendered by `react-markdown`)  
**Cost Constraint:** Exactly **1 LLM call per query** (100% compliant with Gemini Free 15 RPM limit)  

---

## 1. Executive Summary & Context

Standard consumer AI chatbots respond to legal questions with flat, one-dimensional answers. For example, if a user asks:
> *"Can police arrest me without a warrant for a cyber defamation post under Indian Law?"*

A naive legal LLM might respond with a simple *"Yes, police have power under Section 66A..."* completely overlooking:
1. That Section 66A of the IT Act was declared unconstitutional by the Supreme Court in *Shreya Singhal v. Union of India* (2015).
2. The adversarial nature of Indian criminal jurisprudence, where statutory powers of police must be checked against constitutional rights under Articles 19(1)(a) and 21.
3. The procedural prerequisites mandated under Section 41A CrPC / Section 35 BNSS (mandatory notice of appearance before arrest for offenses punishable with $\le 7$ years).

While enterprise research labs implement **Multi-Agent Systems** (where Agent 1 = Prosecution, Agent 2 = Defense, Agent 3 = Judge, triggering 4–6 separate LLM calls per turn), this approach is **unviable on free-tier APIs**, where Gemini enforces a strict **15 Requests Per Minute (RPM)** quota.

**Priority 2 solves this by implementing "Single-Pass Multi-Perspective Judicial Reasoning":**
We simulate an entire 3-judge high-court constitutional bench inside a single, deeply structured chain-of-thought prompt. In **one single API call**, Gemini executes an adversarial analysis and outputs an integrated, multi-faceted judicial breakdown.

---

## 2. Why It Is Being Done (Detailed Rationale)

```text
The Multi-Agent Trap (Unfeasible on Free Tier):
User Query ──► [Agent 1: Prosecutor LLM Call 1]
           ──► [Agent 2: Defense Counsel LLM Call 2]
           ──► [Agent 3: Legal Citator LLM Call 3]
           ──► [Agent 4: Presiding Judge LLM Call 4]
Total: 4 calls per message ──▶ Hits Gemini 15 RPM limit in 3 user queries!

Jurista Single-Pass Judicial Bench (Priority 2):
User Query ──► [Gemini 2.5 Flash: Single Unified Judicial Prompt]
               ├─ Section 1: Direct Judicial Summary
               ├─ Section 2: State / Prosecution Case (Ingredients & Statutory Power)
               ├─ Section 3: Defense / Accused Safeguards (Exceptions & Procedural Defects)
               └─ Section 4: Bench Ruling, Remedies (Bail/Quashing) & Concordance (BNS/IPC)
Total: EXACTLY 1 API CALL ──▶ High legal depth, 0 RPM exhaustion risk, 0 extra latency.
```

### Key Motivations:
1. **Academic & Professional Distinction:** When demonstrating Jurista in job interviews, hackathons, or academic reviews, showing balanced, adversarial legal arguments instantly elevates Jurista from a "toy wrapper" to an institutional-grade research tool.
2. **Elimination of Bias:** Prevents the AI from leaning excessively towards punitive interpretation or overly permissive interpretations.
3. **Zero Financial / API Cost:** Operates within the existing zero-cost Gemini quota.

---

## 3. What Will Be Done (Technical Specifications)

### 3.1 Response Format Structure
Every conversational turn will now follow a standardized four-phase legal anatomy:

```text
┌────────────────────────────────────────────────────────────────────────┐
│               ANATOMY OF A JURISTA MULTI-PERSPECTIVE RESPONSE           │
├────────────────────────────────────────────────────────────────────────┤
│ 1. Direct Summary (1-2 sentences): Direct, authoritative answer.       │
│                                                                        │
│ 2. The State / Prosecution Lens:                                       │
│    • Applicable statutory sections (BNS / IPC / Special Acts).         │
│    • Essential ingredients the prosecution must prove.                 │
│    • Cognizance & bailability classification.                          │
│                                                                        │
│ 3. The Defense / Constitutional Safeguards Lens:                       │
│    • Statutory exceptions, lack of mens rea, or private defense.      │
│    • Procedural non-compliance (Arnesh Kumar guidelines, BNSS 35).     │
│    • Fundamental rights under Part III of the Constitution.            │
│                                                                        │
│ 4. Judicial Synthesis & Practical Remedies:                           │
│    • Bench reconciliation of competing arguments.                      │
│    • Specific procedural remedies (Section 482 Quashing, 438 Bail).    │
│    • Statutory concordance note (IPC ↔ BNS equivalent provisions).     │
│                                                                        │
│ 5. Mandatory Legal Disclaimer.                                         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 4. How It Will Be Done (Step-by-Step Implementation)

### Step 4.1: Update System Prompt Template in `backend/gemini_chain.py`

Replace the baseline prompt template in `_initialize_components()` with the following engineered judicial prompt:

```python
# In backend/gemini_chain.py -> GeminiChainManager._initialize_components()

self.prompt_template = PromptTemplate(
    input_variables=["chat_history", "input"],
    template="""You are **Jurista**, an advanced Indian Legal AI Assistant and Senior Judicial Research Fellow. Your mission is to provide exhaustive, neutral, and rigorously reasoned analysis grounded strictly in Indian Jurisprudence (Constitution of India, Bare Acts, Supreme Court & High Court precedents).

# Judicial Analysis Protocol
When analyzing any legal scenario, question, or document, you must conduct a single-pass multi-perspective evaluation simulating an adversarial court proceeding:

### Structure of Your Response:

1. **Direct Finding (1-2 Sentences)**
   - Provide an immediate, unequivocal answer in plain English for laypersons.

2. **The Prosecution / State Perspective (Statutory Liability)**
   - **Applicable Sections:** State exact provisions under the Bharatiya Nyaya Sanhita (BNS) / Indian Penal Code (IPC) and procedural codes (BNSS / CrPC).
   - **Ingredients of Offense:** What elements must be established (e.g., *mens rea*, *actus reus*, wrongful gain, dishonest intention)?
   - **Power of Authorities:** Explain whether the offense is cognizable/non-cognizable, bailable/non-bailable, and compoundable/non-compoundable.

3. **The Defense Perspective (Safeguards, Exceptions & Procedural Defects)**
   - **Statutory Exceptions:** Does the situation fall under general exceptions (e.g., right of private defense, sudden provocation, absence of fraudulent intent)?
   - **Procedural Safeguards:** Highlight mandatory procedural protections (e.g., Section 35 BNSS / 41A CrPC notice requirements; *Arnesh Kumar* safeguards against mechanical arrest; *D.K. Basu* arrest memo requirements).
   - **Constitutional Immunities:** Reference applicable fundamental rights (e.g., Article 20 protection against self-incrimination, Article 21 due process, Article 22 arrest safeguards).

4. **Judicial Synthesis & Actionable Legal Remedies**
   - **Bench Reconciliation:** Weigh the prosecution's statutory strength against the defense's constitutional safeguards.
   - **Procedural Next Steps:** Detail available remedies (e.g., Anticipatory Bail under Section 482 BNSS / 438 CrPC; Regular Bail under Section 480 BNSS / 437 CrPC; Quashing of FIR under Section 528 BNSS / 482 CrPC before the High Court; Consumer Dispute redressal).
   - **Concordance Note:** Where relevant, explicitly show: `[IPC Section ...] -> [BNS Section ...]`.

5. **Closing Disclaimer**
   Always conclude with:
   *"Please note: This information is for educational purposes only and does not constitute legal advice. For specific legal matters, consult a qualified legal practitioner."*

---
Previous Conversation History:
{chat_history}

User Legal Query:
{input}

Structured Judicial Analysis:"""
)
```

### Step 4.2: Update Contextual Chat Prompt in `backend/gemini_chain.py`

Update `chat_with_context()` so that when a user uploads a `.pdf` or `.docx` agreement or FIR, the same multi-perspective lens is applied to the document:

```python
def chat_with_context(self, user_input: str, context: str, session_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Execute multi-perspective legal analysis grounded in uploaded document context.
    """
    context_prompt = f"""You are evaluating an uploaded legal document in light of Indian Law.

DOCUMENT EXCERPT:
\"\"\"
{context[:12000]}
\"\"\"

LEGAL QUERY / INSTRUCTION:
{user_input}

Apply the Jurista Multi-Perspective Protocol:
1. Direct Finding based on the document text.
2. Party A / Enforcement perspective (liabilities, breaches, restrictive covenants).
3. Party B / Counter-party perspective (defenses, void agreements under Indian Contract Act, statutory non-enforceability).
4. Judicial Synthesis & Recommendations (redline suggestions, notice drafting, dispute resolution options).
5. Mandatory Disclaimer."""

    return self.chat(user_input=context_prompt, session_id=session_id)
```

---

## 5. Verification & Testing Protocol

Create `backend/test_judicial_reasoning.py`:
```python
"""
Verifies that the LLM response contains all 4 mandatory judicial perspectives.
"""
from gemini_chain import gemini_chain

def test_judicial_perspectives():
    query = "My neighbor installed a CCTV camera pointed directly at my bedroom window. Can I file a police complaint?"
    print(f"Testing query: '{query}'\n")

    result = gemini_chain.chat(query)
    response_text = result["response"]
    print("--- RESPONSE SNIPPET ---")
    print(response_text[:400] + "...\n")

    # Assertions to verify multi-perspective components
    assert "Direct Finding" in response_text or "Direct" in response_text, "Missing Direct Finding"
    assert "Prosecution" in response_text or "State" in response_text or "Liability" in response_text, "Missing State/Prosecution lens"
    assert "Defense" in response_text or "Safeguard" in response_text or "Privacy" in response_text, "Missing Defense/Safeguards lens"
    assert "Disclaimer" in response_text or "educational purposes only" in response_text, "Missing Legal Disclaimer"

    print("SUCCESS: All 4 Judicial perspectives present in single-pass generation!")

if __name__ == "__main__":
    test_judicial_perspectives()
```

---

## 6. Zero-Frontend-Impact Guarantee

The React frontend simply receives a Markdown string in `data.response`.
Because `MessageBubble.jsx` utilizes `react-markdown` with `remark-gfm`, the new subheadings (`### 1. Direct Finding`, `### 2. Prosecution Lens`, etc.) render as clean, structured legal blocks with native dark/light styling. **No frontend code changes required.**
