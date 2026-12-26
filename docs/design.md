# Jurista — UI/UX Design System & Specification

**Document:** `docs/design.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Completed Baseline UI (Production)  
**Primary References:** `frontend/src/index.css`, `frontend/tailwind.config.js`, `frontend/src/components/`  

This document describes the production baseline. The [frontend discussion brief](IDE_Context.md#frontend-discussion) records the upcoming landing page, hero, and chat review.

---

## 1. Design Philosophy: The "Harvey-AI" Aesthetic

Legal applications traditionally suffer from one of two extremes:
1. Archaic, cluttered, text-dense portals with overwhelming navigation (e.g., government court portals).
2. Generic consumer AI wrappers with brightly colored toy-like aesthetics unsuitable for professional legal scrutiny.

**Jurista adopts a specialized legal-professional design ethos:**
- **Sovereign & Authoritative:** High-contrast, clean typography, deliberate whitespace, and dignified color accents that inspire confidence in advocates and judicial researchers.
- **Frictionless Workspace:** A split-pane architecture where chat history, document uploads, and conversational output sit comfortably within one cohesive frame.
- **Cognitive Clarity:** Layered formatting for legal outputs: primary executive summaries, structured statutory breakdowns, and clear source grounding.

---

## 2. Color Palette & Theming Tokens

Jurista is built from the ground up with **dynamic Dark and Light mode support**, persisted via `localStorage` and managed by React `ThemeContext`.

### 2.1 Dark Mode (Primary Professional Workspace)
Designed to minimize eye strain during long document review and nighttime research sessions.

| Token | Hex / Class | Semantic Purpose |
|---|---|---|
| `bg-primary` | `#09090b` / `zinc-950` | Primary app background |
| `bg-surface` | `#18181b` / `zinc-900` | Sidebar, cards, message containers |
| `bg-surface-elevated`| `#27272a` / `zinc-800` | Hover states, active thread selection, input container |
| `border-subtle` | `#27272a` / `zinc-800` | Structural dividers, card borders |
| `text-primary` | `#fafafa` / `zinc-50` | Headings, user queries, primary answers |
| `text-secondary` | `#a1a1aa` / `zinc-400` | Timestamps, statutory citations, metadata |
| `accent-gold` | `#d97706` / `amber-600` | Legal accent, branding mark, active search indicators |
| `accent-emerald` | `#10b981` / `emerald-500`| System health indicators, document upload success |

### 2.2 Light Mode (Clean Legal Parchment / Document Reader)
Designed for bright office settings and paper-like reading clarity.

| Token | Hex / Class | Semantic Purpose |
|---|---|---|
| `bg-primary` | `#ffffff` / `white` | Primary app background |
| `bg-surface` | `#f4f4f5` / `zinc-100` | Sidebar, cards, user message bubble |
| `border-subtle` | `#e4e4e7` / `zinc-200` | Dividers, message borders |
| `text-primary` | `#09090b` / `zinc-950` | Crisp high-contrast body text |
| `text-secondary` | `#71717a` / `zinc-500` | Captions, disclaimers |

---

## 3. Typography & Hierarchy

The typography uses system font stacks with fallback to clean sans-serif geometric fonts (`Inter`, `system-ui`, `-apple-system`, `sans-serif`), styled using Tailwind CSS:

- **H1 (Hero / Brand Display):** `text-3xl md:text-5xl font-bold tracking-tight text-zinc-900 dark:text-zinc-50`
- **H2 (Section Headings):** `text-xl md:text-2xl font-semibold tracking-normal text-zinc-800 dark:text-zinc-100`
- **Body Text:** `text-sm md:text-base leading-relaxed text-zinc-700 dark:text-zinc-300`
- **Statutory / Citation Text:** `text-xs font-mono tracking-wide text-amber-600 dark:text-amber-400`
- **Legal Disclaimer:** `text-xs italic text-zinc-500 dark:text-zinc-400 border-t border-zinc-200 dark:border-zinc-800 pt-2 mt-4`

---

## 4. Key Component Layouts

### 4.1 The Split-Pane Chat Workspace (`ChatPage.jsx`)
```text
┌──────────────────────────────────────────────────────────────────────────────────┐
│ Top Navbar: Jurista Logo | Connection Status | Force-Search Toggle | Theme Toggle│
├────────────────────┬─────────────────────────────────────────────────────────────┤
│ ChatSidebar        │ ChatArea                                                    │
│                    │                                                             │
│ [+ New Research]   │ ┌─────────────────────────────────────────────────────────┐ │
│                    │ │ WelcomeScreen (if empty)                                │ │
│ 🔍 Filter threads  │ │ • Legal prompt cards (BNS conversion, Bail rights, etc.)│ │
│                    │ └─────────────────────────────────────────────────────────┘ │
│ Threads List:      │                                                             │
│ • "Section 420..." │ [User Message Bubble]                                       │
│ • "Contract review"│ [AI Message Card with Markdown & Citations]                │
│ • "Bail petition"  │ [Source Chips: LiveLaw | Supreme Court | Indian Kanoon]     │
│                    │                                                             │
│                    │ ┌─────────────────────────────────────────────────────────┐ │
│ [Clear All]        │ │ ChatInput: Textarea | 📎 Upload | 🔍 Search | 🚀 Submit │ │
│                    │ └─────────────────────────────────────────────────────────┘ │
└────────────────────┴─────────────────────────────────────────────────────────────┘
```

### 4.2 Message Bubble Design (`MessageBubble.jsx`)
- **User Queries:** Aligned right, rendered in an elevated pill with subtle borders.
- **AI Legal Responses:** Full-width card with clean spacing:
  - Custom markdown styling for headings, lists, and inline legal citations.
  - Interactive copy button with animated checkmark confirmation.
  - Attached source pills with external link triggers.
  - Mandatory closing disclaimer block.

### 4.3 Intelligent Source Chips (`SourceChips.jsx`)
When DuckDuckGo or web search is synthesized into an answer, the sources are rendered as interactive metadata pills below the message:
- Shows the source domain (e.g., `livelaw.in`, `barandbench.com`).
- Displays snippet preview on hover.
- Safely links out with `rel="noopener noreferrer"`.

---

## 5. Animation & Motion Engineering (`Framer Motion`)

Motion is used strictly to enhance perceived responsiveness and provide visual hierarchy, never as distracting decoration:
- **Message Appearance:** Subtle fade-up transition (`opacity: 0, y: 12` $\rightarrow$ `opacity: 1, y: 0`).
- **Sidebar Collapse:** Smooth horizontal slide on desktop; off-canvas slide-over overlay with backdrop blur on mobile.
- **Typing Indicator:** Triple pulsing dot animation (`framer-motion` keyframes) to indicate active Gemini inference.
- **Scroll Reveal:** Smooth reveal triggers across marketing sections on the Home and About pages.
