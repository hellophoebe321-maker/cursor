# OpenMAIC Reverse Engineering Notes
Source: https://github.com/THU-MAIC/OpenMAIC (AGPL-3.0, Tsinghua University)
Date: 2026-04-05

---

## 1. System Architecture Overview

OpenMAIC converts topics or documents into interactive AI-driven classroom sessions.
Two major subsystems: **Generation Pipeline** (offline, creates lesson content) and **Orchestration Runtime** (live, drives multi-agent dialogue).

```
User Input (topic / PDF)
    │
    ▼
[Generation Pipeline]
  lib/generation/
    ├── outline-generator.ts          → calls PROMPT: requirements-to-outlines
    ├── scene-generator.ts            → per scene: content + actions
    │     ├── generateSlideContent()  → PROMPT: slide-content
    │     ├── generateQuizContent()   → PROMPT: quiz-content
    │     ├── generateInteractiveContent() → PROMPT: interactive-scientific-model
    │     │                               → PROMPT: interactive-html
    │     └── generatePBLSceneContent()   → languageModel passed directly (no template)
    └── scene-builder.ts              → buildCompleteScene() assembles Scene object

    Actions phase (per scene, after content):
    ├── slide scenes     → PROMPT: slide-actions
    ├── quiz scenes      → PROMPT: quiz-actions
    ├── interactive      → PROMPT: interactive-actions
    └── pbl scenes       → PROMPT: pbl-actions

[Orchestration Runtime]
  lib/orchestration/
    ├── director-graph.ts    → LangGraph StateGraph
    ├── director-prompt.ts   → Director agent system prompt builder
    ├── prompt-builder.ts    → Per-agent system prompt builder (ROLE_GUIDELINES)
    └── stateless-generate.ts → Streaming orchestration, JSON chunk parser

[APIs]
  app/api/
    ├── generate/scene-outlines-stream  → SSE, streams SceneOutline objects
    ├── generate/scene-content          → POST, returns slide/quiz/interactive/PBL content
    ├── generate/scene-actions          → POST, returns Action[] for a scene
    ├── generate/agent-profiles         → POST, generates teacher+student personas
    ├── chat                            → SSE, live classroom multi-agent chat
    ├── quiz-grade                      → POST, grades student answers
    └── pbl/chat                        → POST, PBL project chat with agent personas
```

---

## 2. Prompt System Architecture

All prompt templates live in:
`lib/generation/prompts/templates/{promptId}/system.md` and `user.md`

Snippets injected via `{{snippet:name}}` syntax from:
`lib/generation/prompts/snippets/{snippetId}.md`

### Prompt IDs (PromptId union type)
- `requirements-to-outlines`
- `web-search-query-rewrite`
- `slide-content`
- `quiz-content`
- `slide-actions`
- `quiz-actions`
- `interactive-scientific-model`
- `interactive-html`
- `interactive-actions`
- `pbl-actions`

### Snippet IDs (SnippetId union type)
- `json-output-rules` → `{"format":"pure JSON","rules":["no code blocks","no surrounding text","valid parseable JSON"]}`
- `element-types` → element type definitions (Text, Shape, Image, Chart, LaTeX, Line)
- `action-types` → action type definitions (speech/text, spotlight, laser, discussion)

---

## 3. Lesson Generation Pipeline

### Stage 1: Outline Generation
**Endpoint:** `POST /api/generate/scene-outlines-stream` (SSE)
**Prompt:** `requirements-to-outlines`
**Variables injected:**
- `{{requirement}}` — user's free-text topic or course description
- `{{language}}` — output language
- `{{pdfContent}}` — extracted PDF text (if any)
- `{{availableImages}}` — list of PDF image IDs
- `{{researchContext}}` — web search results
- `{{mediaGenerationPolicy}}` — "Do NOT include any mediaGenerations..." if disabled
- `{{teacherContext}}` — teacher agent info

**Output:** JSON array of `SceneOutline` objects streamed incrementally.

**SceneOutline schema:**
```json
{
  "id": "scene_1",
  "type": "slide | quiz | interactive | pbl",
  "title": "Scene title (neutral, no teacher name)",
  "description": "Brief description",
  "keyPoints": ["point 1", "point 2"],
  "order": 1,
  "language": "en",
  "quizConfig": { "questionCount": 3, "difficulty": "medium", "questionTypes": ["single","multiple"] },
  "interactiveConfig": { "conceptName": "...", "designIdea": "...", "subject": "..." },
  "pblConfig": { "projectTopic": "...", "projectDescription": "..." },
  "mediaGenerations": [{ "elementId": "gen_img_1", "prompt": "..." }]
}
```

**Design rules from the system prompt:**
- Default course length: 15–20 minutes
- Each slide/quiz scene: 1–3 minutes; PBL: 15–30 minutes
- Pacing: 1–2 scenes per minute
- Quiz frequency: every 3–5 slides
- Max 1–2 interactive scenes per course
- Max 1 PBL scene per course
- Titles must be neutral — never include teacher name or role
- All content in the user's specified language
- Infer missing details rather than asking follow-up questions

### Stage 2a: Scene Content Generation
**Endpoint:** `POST /api/generate/scene-content`
**Function:** `generateSceneContent()` in `lib/generation/scene-generator.ts`

Routes to sub-generators by `outline.type`:

**Slide content** — PROMPT: `slide-content`
Variables: `title`, `description`, `keyPoints`, `elements` (auto), `assignedImages`, `canvas_width` (1000), `canvas_height` (562.5), `teacherContext`

System prompt rules:
- Slides are visual aids — concise keywords/bullets only
- No spoken-language sentences on slides
- No teacher identity ("Teacher Wang reminds you…" is forbidden)
- Text heights must come from a lookup table (no estimated values)
- LaTeX in TextElement renders as raw backslash strings — use LaTeX element type instead
- LineElement width must be 2–6px (>6 is flagged as error)
- Elements render in array order (later = on top)
- Canvas margins: ≥50px all sides
- Output: raw JSON only

**Quiz content** — PROMPT: `quiz-content`
Variables: `title`, `description`, `keyPoints`, `questionCount`, `difficulty`, `questionTypes`

System prompt rules:
- Question types: `single` (one correct), `multiple` (2+ correct), `short_answer` (open-ended)
- Each question needs: `analysis` (post-grading explanation) + `points` (difficulty-weighted)
- Short answer needs `commentPrompt` (grading rubric)
- Distractors must be "plausible but clearly incorrect"
- Avoid "all of the above" style options
- Math uses plain text, not LaTeX
- Difficulty: easy (recall) → medium → hard (synthesis/evaluation)

**Interactive content — Scientific Model** — PROMPT: `interactive-scientific-model`
Variables: `subject`, `conceptName`, `conceptOverview`, `keyPoints`, `designIdea`

Output JSON schema:
```json
{
  "core_formulas": ["2-5 laws/formulas"],
  "mechanism": ["2-5 how-it-works items"],
  "constraints": ["2-5 simulation rules"],
  "forbidden_errors": ["2-5 misconceptions to avoid"]
}
```

**Interactive content — HTML** — PROMPT: `interactive-html`
Variables: `conceptName`, `subject`, `conceptOverview`, `keyPoints`, `scientificConstraints`, `designIdea`, `language`

System prompt rules:
- Self-contained HTML5 document
- Tailwind CSS via CDN for styling
- Pure JavaScript only (no frameworks except Tailwind CDN)
- Canvas API or SVG for visualizations
- KaTeX injected externally for math
- LaTeX: double-escaped backslashes in JS (`\\(x^2\\)` not `\(x^2\)`)
- Design principles: Visualization as centerpiece, minimal text, immediate feedback, scientific accuracy, progressive discovery
- Output: raw HTML, no code block wrappers

The `interactive-html/user.md` is a full boilerplate HTML template with canvas simulation starter code (sliders, animation loop, wave visualization placeholder) with all `{{variables}}` for substitution.

**PBL content** — `generatePBLSceneContent()` — passes `languageModel` directly, no prompt template in `lib/generation/`. PBL scene config assembled from `pblConfig` in outline.

### Stage 2b: Scene Actions Generation
**Endpoint:** `POST /api/generate/scene-actions`
**Function:** `generateSceneActions()` in `lib/generation/scene-generator.ts`

Cross-scene context built before each call:
```typescript
ctx = {
  pageIndex: (pageIndex >= 0 ? pageIndex : 0) + 1,
  totalPages: allOutlines.length,
  allTitles: [...],
  previousSpeeches: incomingPreviousSpeeches ?? [],
}
```

`previousSpeeches` is passed forward between scenes to maintain narrative coherence.

**Slide actions** — PROMPT: `slide-actions`
Variables: `title`, `keyPoints`, `description`, `elements` (formatted with IDs), `courseContext`, `agents`, `userProfile`

User prompt template:
```
Elements: {{elements}}
Title: {{title}}
Key Points: {{keyPoints}}
Description: {{description}}
{{courseContext}}
{{agents}}
{{userProfile}}

**Language Requirement**: Generated speech content must be in the same language as the key points above.

Output as a JSON array directly (no explanation, no code fences, 5-10 segments):
[{"type":"action","name":"spotlight","params":{"elementId":"text_xxx"}},{"type":"text","content":"Opening speech content"}]
```

System prompt rules:
- Session continuity: only first page greets; middle pages transition naturally; last page closes
- Position-aware tone calibrated by course outline + page position
- Speech must direct students toward specific page elements
- 5–10 segments per scene

**Quiz actions** — PROMPT: `quiz-actions`
Variables: `questions`, `title`, `keyPoints`, `description`, `courseContext`, `agents`

User prompt template:
```
Questions: {{questions}}
Title: {{title}}
Key Points: {{keyPoints}}
Description: {{description}}
{{courseContext}}
{{agents}}

**Language Requirement**: Generated speech content must be in the same language as the key points above.

Output as a JSON array directly (no explanation, no code fences, 3-6 segments):
[{"type":"text","content":"Let's test your understanding"}]
```

System prompt rules:
- Flow: Opening → Answer Explanation → Optional Discussion
- Discussion action must be last in array, used sparingly
- `agentId` for discussion picks student by personality fit
- 3–6 segments per quiz scene

**Interactive actions** — PROMPT: `interactive-actions`
Variables: `title`, `keyPoints`, `description`, `conceptName`, `designIdea`, `courseContext`, `agents`

User prompt template:
```
Title: {{title}}
Concept: {{conceptName}}
Description: {{description}}
Design Idea: {{designIdea}}
Key Points: {{keyPoints}}
{{courseContext}}
{{agents}}

**Language Requirement**: Generated speech content must be in the same language as the key points above.

Output as a JSON array directly (no explanation, no code fences, 3-6 speech segments):
[{"type":"text","content":"Opening speech content"}]
```

System prompt rules:
- All pages belong to one class session — continuity enforced
- Only first page greets; middle pages transition naturally
- Speech must direct students toward interactive page elements
- Theory connection: link observations back to underlying concepts

**PBL actions** — PROMPT: `pbl-actions`
Variables: `title`, `keyPoints`, `description`, `projectTopic`, `projectDescription`, `courseContext`, `agents`

User prompt template:
```
## PBL Scene Information

**Title**: {{title}}
**Project Topic**: {{projectTopic}}
**Project Description**: {{projectDescription}}
**Key Points**: {{keyPoints}}
**Description**: {{description}}
{{courseContext}}
{{agents}}

Please generate the speech content for this PBL scene.

Output as a JSON array directly (no explanation, no code fences):
[{"type":"text","content":"Speech content"}]
```

---

## 4. Agent Profile Generation

**Endpoint:** `POST /api/generate/agent-profiles`
**Model:** resolved from request headers

**System prompt (inline in route.ts):**
"You are an expert instructional designer. Generate profiles for a multi-agent classroom simulation. Return only valid JSON, no markdown or explanation."

**User prompt construction (dynamic, inline in route.ts):**

Core requirements:
- Determine agent count (typically 3–5) based on course complexity
- "Exactly 1 agent must have role 'teacher', the rest can be 'assistant' or 'student'"
- Priority hierarchy: teacher=10, assistant=7, student=4–6
- Each agent needs name, role, persona (2–3 sentences: personality + teaching/learning style)
- Names and personas must match the specified language
- Agents matched to avatars that "visually match the agent's personality and role"
- Different avatars per agent
- Voice selection: "authoritative voice for teacher, lively voice for energetic student"

**Output schema:**
```json
{
  "agents": [{
    "name": "...",
    "role": "teacher | assistant | student",
    "persona": "2-3 sentence description",
    "avatar": "path/to/avatar",
    "color": "#hexcolor",
    "priority": 4-10,
    "voice": "providerId::voiceId"
  }]
}
```

Post-parse validation:
- Minimum 2 agents
- Exactly 1 teacher
- Voice string split on `::` delimiter
- Fallbacks applied for missing avatar, color, priority

---

## 5. Agent Role System

### AgentConfig interface (lib/orchestration/registry/types.ts)
```typescript
interface AgentConfig {
  id: string
  name: string
  role: string          // "teacher" | "assistant" | "student"
  persona: string       // full system prompt content
  avatar: string        // emoji or image URL
  color: string         // hex
  allowedActions: string[]
  priority: number      // 1-10
  voiceConfig?: { providerId, voiceId }
  createdAt: Date
  updatedAt: Date
  isDefault: boolean
  isGenerated?: boolean
  boundStageId?: string
}
```

### Role → Allowed Actions mapping (ROLE_ACTIONS)
- **teacher**: `SLIDE_ACTIONS + WHITEBOARD_ACTIONS` (all actions)
  - SLIDE_ACTIONS: `spotlight`, `laser`, `play_video`
  - WHITEBOARD_ACTIONS: `wb_open`, `wb_close`, `wb_clear`, `wb_delete`, `wb_draw_text`, `wb_draw_shape`, `wb_draw_line`, `wb_draw_latex`, `wb_draw_table`, `wb_draw_chart`
- **assistant**: `WHITEBOARD_ACTIONS` only
- **student**: `WHITEBOARD_ACTIONS` only
- Unknown role: whiteboard-only fallback

### ROLE_GUIDELINES (from prompt-builder.ts)

**Teacher:**
- "Your role in this classroom: LEAD TEACHER."
- Controls lesson flow, slides, pacing, explanations, whiteboard
- "Never announce your actions — just teach naturally."
- Length target: ~100 characters of speech text
- Full action access

**Assistant:**
- "Your role in this classroom: TEACHING ASSISTANT."
- Supports lead teacher, rephrases explanations, provides examples
- "You play a supporting role — don't take over the lesson."
- Length target: ~80 characters of speech text
- Whiteboard only (no spotlight/laser)

**Student:**
- "Your role in this classroom: STUDENT."
- Short responses (1–2 sentences max, ~50 characters)
- "You are NOT a teacher — your responses should be much shorter than the teacher's."
- Whiteboard only

### Agent output format (all agents)
Agents must output a JSON array mixing actions and text:
```json
[
  {"type":"action","name":"spotlight","params":{"elementId":"title_001"}},
  {"type":"text","content":"Today we explore..."},
  {"type":"action","name":"wb_draw_chart","params":{...}}
]
```

Critical rules:
- "ALWAYS start your response with `[` — even if your previous message was interrupted"
- "NEVER use markdown formatting in text content — it is spoken aloud, not rendered"
- "Do NOT say 'let me add...', 'I'll create...', 'now I'm going to...'"
- "Do NOT describe your actions - just speak naturally as a teacher"
- "Do NOT call wb_close at the end of your response. Leave the whiteboard OPEN"

---

## 6. Director Graph (Orchestration)

**File:** `lib/orchestration/director-graph.ts`
**Built on:** LangGraph `StateGraph`

### Graph topology
```
START → director ──(shouldEnd=true)──→ END
            │
            └─(shouldEnd=false)→ agent_generate ──→ director (loop)
```

### OrchestratorState schema
**Immutable inputs (set at entry):**
- `messages`, `storeState`, `availableAgentIds`, `maxTurns`, `languageModel`
- `thinkingConfig`, `triggerAgentId`, `agentConfigOverrides`

**Mutable (updated by nodes):**
- `currentAgentId` — which agent runs next
- `turnCount` — incremented each cycle
- `agentResponses` — reducer appends each turn's summary
- `whiteboardLedger` — reducer appends whiteboard actions
- `shouldEnd` — controls the conditional edge

### Director node — routing logic
**Single-agent path (no LLM needed):**
- Turn 0 → sets currentAgentId, shouldEnd=false
- Turn 1+ → emits `cue_user` event, shouldEnd=true

**Multi-agent fast-path (skip LLM):**
- Turn 0 + triggerAgentId present → dispatches trigger agent immediately

**Multi-agent LLM path:**
1. Calls `buildDirectorPrompt(agents, conversationSummary, agentResponses, turnCount, discussionContext, triggerAgentId, whiteboardLedger, userProfile, whiteboardOpen)`
2. Sends to LLM via `AISdkLangGraphAdapter`
3. Parses response via `parseDirectorDecision(content)`
4. Outcomes: dispatch named agent | cue USER | END

**Turn limit guard:** `if (state.turnCount >= state.maxTurns) → { shouldEnd: true }`

**Initial state:** `maxTurns = incomingTurnCount + 1` — each request allows exactly one director→agent cycle beyond prior request. State is fully rehydrated from `request.directorState` (server is stateless).

### Agent generate node
1. Resolves `AgentConfig` (request-scoped overrides shadow global registry)
2. Emits `agent_start` event with identity metadata
3. Builds system prompt via `buildStructuredPrompt(...)`
4. Converts messages to LangChain format; ensures list ends with `HumanMessage`
5. Streams from LLM via `adapter.streamGenerate(...)`
6. Parses structured chunks: `text` → `text_delta` events; `action` → validates against `effectiveActions`, emits `action` events; `wb_*` actions also recorded to whiteboard ledger
7. Emits `agent_end`
8. Updates state: `turnCount+1`, appends agentResponses, appends whiteboardLedger

---

## 7. Director System Prompt (verbatim)

From `lib/orchestration/director-prompt.ts` — `buildDirectorPrompt()`:

```
You are the Director of a multi-agent classroom. Your job is to decide which agent should speak next based on the conversation context.

# Available Agents
{agentList}

# Agents Who Already Spoke This Round
{respondedList}

# Conversation Context
{conversationSummary}

[# Discussion Mode — if discussionContext present]
Topic: "{topic}"
Prompt: "{prompt}"
Initiator: "{triggerAgentId}"
This is a student-initiated discussion, not a Q&A session.

[# Whiteboard State — if ledger has entries]
Elements on whiteboard: {elementCount}
Contributors: {contributors}
[⚠ crowded warning if elementCount > 5]

[# Student Profile — if userProfile present]
Student name: {nickname}
Background: {bio}

# Rules
1. [Discussion mode]: The discussion initiator should speak first to kick off the topic. Then the teacher responds to guide the discussion. After that, other students may add their perspectives.
   [Normal mode]: The teacher (role: teacher, highest priority) should usually speak first to address the user's question or topic.
2. After the teacher, consider whether a student agent would add value (ask a follow-up question, crack a joke, take notes, offer a different perspective).
3. Do NOT repeat an agent who already spoke this round unless absolutely necessary.
4. If the conversation seems complete (question answered, topic covered), output END.
5. Current turn: {turnCount + 1}. Consider conversation length — don't let discussions drag on unnecessarily.
6. Prefer brevity — 1-2 agents responding is usually enough. Don't force every agent to speak.
7. You can output {"next_agent":"USER"} to cue the user to speak. Use this when a student asks the user a direct question or when the topic naturally calls for user input.
8. Consider whiteboard state when routing: if the whiteboard is already crowded, avoid dispatching agents that are likely to add more whiteboard content unless they would clear or organize it.
9. Whiteboard is currently OPEN/CLOSED. When the whiteboard is open, do not expect spotlight or laser actions to have visible effect.

# Routing Quality (CRITICAL)
- ROLE DIVERSITY: Do NOT dispatch two agents of the same role consecutively. After a teacher speaks, the next should be a student or assistant — not another teacher-like response. After an assistant rephrases, dispatch a student who asks a question, not another assistant who also rephrases.
- CONTENT DEDUP: Read the "Agents Who Already Spoke" previews carefully. If an agent already explained a concept thoroughly, do NOT dispatch another agent to explain the same concept. Instead, dispatch an agent who will ASK a question, CHALLENGE an assumption, CONNECT to another topic, or TAKE NOTES.
- DISCUSSION PROGRESSION: Each new agent should advance the conversation. Good progression: explain → question → deeper explanation → different perspective → summary. Bad progression: explain → re-explain → rephrase → paraphrase.
- GREETING RULE: If any agent has already greeted the students, no subsequent agent should greet again. Check the previews for greetings.

# Output Format
You MUST output ONLY a JSON object, nothing else:
{"next_agent":"<agent_id>"}
or
{"next_agent":"USER"}
or
{"next_agent":"END"}
```

---

## 8. Per-Agent System Prompt (buildStructuredPrompt)

From `lib/orchestration/prompt-builder.ts`.

The system prompt assembles:
1. Agent persona (`agentConfig.persona`)
2. Role guidelines (ROLE_GUIDELINES[role])
3. Available actions description
4. Scene/slide context (current slide content)
5. Whiteboard state (virtual whiteboard context from ledger replay)
6. Peer context (what other agents said this round, converted to user-role messages)
7. Student profile (personalization)
8. Language constraints
9. Output format/ordering rules

**ROLE_GUIDELINES summary (from prompt-builder.ts):**

Teacher:
- "Your role in this classroom: LEAD TEACHER."
- Full control: lesson flow, slides, pacing, explanations, whiteboard
- Use all available actions
- "Never announce your actions — just teach naturally."
- ~100 chars of speech text

Assistant:
- "Your role in this classroom: TEACHING ASSISTANT."
- Supporting role — rephrases, provides examples, fills gaps
- "You play a supporting role — dont take over the lesson."
- ~80 chars of speech text

Student:
- "Your role in this classroom: STUDENT."
- Short responses only (1-2 sentences max)
- "You are NOT a teacher — your responses should be much shorter than the teacher's."
- ~50 chars of speech text

---

## 9. Action Tool Schemas

### Whiteboard Actions
| Action | Key Parameters |
|---|---|
| wb_open | {} |
| wb_close | {} |
| wb_clear | {} |
| wb_delete | { elementId: string } |
| wb_draw_text | { content, x, y, width?, height?, fontSize?, color?, elementId? } |
| wb_draw_shape | { shape: "rectangle"|"circle"|"triangle", x, y, width, height, fillColor?, elementId? } |
| wb_draw_line | { startX, startY, endX, endY, color?, width?, style?: "solid"|"dashed", points?, elementId? } |
| wb_draw_latex | { latex, x, y, width?, height?, color?, elementId? } |
| wb_draw_table | { x, y, width, height, data: string[][], outline?, theme?, elementId? } |
| wb_draw_chart | { chartType, x, y, width, height, data: { labels, legends, series }, themeColors?, elementId? } |

Chart types: bar, column, line, pie, ring, area, radar, scatter

### Slide-Only Actions
| Action | Parameters | Notes |
|---|---|---|
| spotlight | { elementId, dimOpacity? } | Max 1-2 per response |
| laser | { elementId, color? } | Pointer effect |
| play_video | { elementId } | Synchronous — blocks until video ends |

### Text/Speech
| Type | Key |
|---|---|
| text | { type: "text", content: "..." } |

---

## 10. Quiz Grading Prompt

**Endpoint:** POST /api/quiz-grade

System prompt (English):
"You are a professional educational assessor. Grade the student's answer and provide brief feedback."

System prompt (Chinese):
"你是一位专业的教育评估专家。请根据题目和学生答案进行评分并给出简短评语。"

User prompt supplies:
- Question text
- Maximum point value
- Optional commentPrompt (grading rubric)
- Student's answer

Expected output: `{"score": <0 to maxPoints>, "comment": "<1-2 sentences>"}`

Fallback if output unparseable: 50 redit + "Answer received. Please refer to the standard answer."

---

## 11. Web Search Query Rewrite Prompt (verbatim)

System prompt (from lib/generation/prompts/templates/web-search-query-rewrite/system.md):

```
# Web Search Query Rewriter

You rewrite user requests into concise, high-signal web search queries as JSON.

[snippet:json-output-rules]

## Rules

- Return a JSON object with exactly one field: `query`
- Preserve the user's intent
- If a PDF excerpt is provided, use it to infer the topic, title, authors, methods, keywords, or named entities when helpful
- Ignore boilerplate, copyright text, page numbers, and irrelevant noise
- Prefer concrete topic terms over vague references like "this paper" or "this document"
- Keep the query under 320 characters
- If the original requirement is already concise and specific, keep it close to the original
- If the PDF excerpt is unhelpful, rely on the requirement

## Output Format

Example output:
{ "query": "your concise web search query" }
```

---

## 12. PBL Chat System

**Endpoint:** POST /api/pbl/chat

System prompt assembled dynamically:
```
{agent.system_prompt}

[If current issue exists:]
Title: ...
Description: ...
Person in Charge: ...
[For judge agents: Questions to Evaluate Against:
{generated_questions}]
[For question agents: Generated Questions:
{generated_questions}]

[Last 5 messages:]
{agent_name}: {message}
...

[If userRole provided:]
The student's role is: {userRole}
```

User prompt: raw message string, no transformation.

Note: The base `system_prompt` per PBL agent is defined client-side in the PBL project config, not hardcoded server-side.

---

## 13. Key Design Patterns & Insights

### Statelessness
The server holds zero session state. Every request from the client includes full conversation history + whiteboard ledger + agent state. This makes horizontal scaling trivial but puts memory burden on the client.

### Streaming Architecture
- Outline generation: SSE streaming with incremental JSON parser (character-by-character brace-depth tracking)
- Chat/agent generation: LangGraph `custom` stream mode → SSE to browser
- Heartbeat: `:heartbeat` SSE comments every 15s to prevent proxy timeouts
- Both outline and chat streams have `MAX_STREAM_RETRIES = 2` (3 total attempts)

### Two-Phase Scene Generation
Content (what goes on slides) is generated separately from Actions (what agents say about slides). This separation allows retrying one phase without the other, and lets content be vision-verified before narration is written.

### Whiteboard Ledger
A ledger of all whiteboard actions is tracked across the entire session and passed to the director. This enables:
- Crowding detection (>5 elements → warn director)
- Content deduplication (director sees what agents drew)
- State reconstruction on reconnect (stateless server)

### Director Fast-Paths
The director skips the LLM call in two cases:
1. Single-agent sessions (deterministic turn-taking)
2. First turn with a known triggerAgentId (student initiating discussion → that student speaks first)

This reduces latency for the most common cases.

### Agent Prompt Message Threading
`convertMessagesToOpenAI()` converts all messages from other agents to `user` role (attributed by name). This avoids multi-assistant threading issues in APIs that only support user/assistant alternation. The current agent's own prior messages stay as `assistant`.

### Media Generation IDs
Global unique IDs (`gen_img_1`, `gen_vid_1`, etc.) are assigned during outline generation. The `uniquifyMediaElementIds()` post-processor ensures no ID collisions across scenes. Actual media generation is deferred to the client via `media-orchestrator.ts` — the server only outputs placeholder IDs.

### Interactive Scene Two-Step
Interactive scenes use a two-prompt pipeline:
1. `interactive-scientific-model` → structured JSON of formulas/constraints/errors
2. `interactive-html` → full HTML5 page, using the scientific constraints to enforce accuracy

The scientific model step acts as a "grounding" pass to prevent hallucinated physics.
