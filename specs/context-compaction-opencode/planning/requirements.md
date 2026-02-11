# Context Compaction System - Requirements

## Document Information
- **Feature**: Context Compaction System for OpenCode
- **Status**: Planning
- **Created**: 2026-01-23
- **Based On**: Successfully implemented spec from `/Users/rna/Desktop/CONCEPTUAL/comparison/context-compaction`

---

## 1. Problem Statement

### 1.1 The Core Issue

OpenCode sessions accumulate conversation history over time. As conversations grow, they approach model context limits (typically 128K-200K tokens). When context limits are reached, the session becomes unusable unless the history is managed.

**Current State**:
- OpenCode has basic compaction (summarization + pruning)
- Auto-triggers when approaching context limits
- Provides minimal user control or visibility

**Critical Bug Discovered**:
- Current implementation **lacks boundary rule pattern**
- Multiple compactions cause **exponential context growth**
- Without boundaries: 1st compaction → 51 items, 2nd → 52 items, 3rd → 53 items (grows indefinitely!)
- This defeats the purpose of compaction

### 1.2 User Impact

**Without Proper Compaction**:
- Users forced to start new sessions, losing conversation context
- No way to preserve important messages/decisions
- No visibility into when context will overflow
- Cannot manually trigger compaction at logical boundaries
- Long-running sessions become impossible

**Pain Points**:
1. **Loss of Context**: Starting new session means losing accumulated knowledge
2. **Unpredictability**: No warning when approaching limits
3. **Lack of Control**: Cannot choose when to compact
4. **No Preservation**: Important messages may get compacted away
5. **No Continuity**: Cannot resume previous sessions effectively

---

## 2. Goals & Success Criteria

### 2.1 Primary Goals

1. **Enable Unlimited Sessions**
   - Sessions can continue indefinitely through multiple compactions
   - Each compaction maintains stable context size (no exponential growth)
   - Critical bug fixed with boundary rule pattern

2. **User Control & Visibility**
   - Users can manually trigger compaction at logical points
   - Real-time visibility into context usage (token counts)
   - Warnings before overflow
   - Compaction history tracking

3. **Knowledge Preservation**
   - Users can pin important messages to protect from compaction
   - Export session knowledge to structured format
   - Import knowledge into fresh sessions
   - Session continuity across restarts

4. **Intelligent Compaction**
   - Multi-layer system: prune → summarize → handoff → full
   - Agent-aware compaction (preserve agent-specific data)
   - Configurable thresholds and protection windows

### 2.2 Success Metrics

**Quantitative**:
- ✅ Sessions with 5+ compactions maintain stable token count (±5%)
- ✅ Compaction completes in <10s for 200-message sessions
- ✅ >90% of critical information preserved (user-judged post-compaction)
- ✅ Token counting accurate within ±5%
- ✅ No context overflow errors after compaction

**Qualitative**:
- ✅ Users feel confident continuing long sessions
- ✅ Compaction feels transparent (users understand what's happening)
- ✅ Users can control when and how compaction occurs
- ✅ Session resume feels seamless

### 2.3 Non-Goals (Out of Scope)

- ❌ Semantic search across compacted history (future phase)
- ❌ Automatic rehydration of compacted content (future phase)
- ❌ Cross-session knowledge graphs (future phase)
- ❌ Cloud-based session storage (local only)
- ❌ Real-time collaboration on sessions (single-user)

---

## 3. User Stories & Scenarios

### 3.1 Core User Stories

**US-1: Unlimited Session Continuation**
```
As a developer working on a complex feature,
I want my session to continue indefinitely,
So that I can maintain context across days/weeks of work.

Acceptance:
- Session survives 5+ compactions without growing
- Conversation flows naturally after compaction
- No manual intervention required (auto-compaction)
```

**US-2: Manual Compaction Control**
```
As a user about to start a new phase of work,
I want to manually trigger compaction,
So that I can create a clean checkpoint before proceeding.

Acceptance:
- `opencode compact` command works
- Dry-run preview shows what will be compacted
- Can add custom preservation instructions
```

**US-3: Context Visibility**
```
As a user with a long session,
I want to see how much context I'm using,
So that I know when compaction might occur.

Acceptance:
- Footer shows "156K / 200K (78%)" in real-time
- Color codes: green <75%, yellow 75-90%, red >90%
- Warning at 3+ compactions (degradation alert)
```

**US-4: Protect Important Messages**
```
As a user who just discussed critical requirements,
I want to pin those messages,
So that they're never compacted away.

Acceptance:
- `opencode context pin <messageID>` works
- Pinned messages show indicator in UI
- Compaction skips pinned messages
- Can add notes to pins for context
```

**US-5: Export Session Knowledge**
```
As a user finishing a major session,
I want to export the accumulated knowledge,
So that I can import it into a fresh session later.

Acceptance:
- `opencode context export session.json` creates structured export
- Export includes: entities, constraints, next steps
- Import creates fresh session (0 compactions) with knowledge loaded
```

**US-6: Session Resume**
```
As a user returning to a project after days away,
I want to quickly resume my session,
So that I don't waste time catching up.

Acceptance:
- `opencode context resume` loads session in ~10s
- Shows: last compaction summary, active todos, session stats
- Optional deep analysis mode for drift detection
```

### 3.2 Detailed Scenarios

**Scenario A: Long Feature Development**

*Context*: User working on complex feature spanning 3 days

1. Day 1: User starts session, accumulates 80K tokens
2. Day 2: Context reaches 160K tokens (80% of 200K limit)
3. Footer shows yellow warning, suggests manual compaction
4. User types `opencode compact --focus="Preserve API design decisions"`
5. System compacts to 90K tokens (70K recent + 20K summary)
6. User continues work, reaches 170K tokens again
7. Auto-compaction triggers at 88% threshold (Layer 2)
8. Session continues indefinitely...

*Success*: User completes feature without losing context

---

**Scenario B: Research Session**

*Context*: User exploring unfamiliar codebase

1. User spends 2 hours with `explore` agent analyzing code
2. Accumulates 150K tokens of exploration notes
3. User finds critical security issue, pins those messages
4. Context approaches limit, auto-compaction triggers
5. Compaction preserves pinned messages, summarizes exploration
6. User exports findings: `opencode context export security-findings.json`
7. Later, imports into fresh session for presentation to team

*Success*: Critical findings preserved and shareable

---

**Scenario C: Agent Handoff**

*Context*: User switches between agents during work

1. User starts with `build` agent, implements backend
2. Switches to `explore` agent to understand frontend patterns
3. Switches to `plan` agent to design integration
4. Each agent adds specialized context (code, analysis, plans)
5. Context reaches 180K tokens
6. Layer 3 compaction (cross-agent handoff) triggers
7. System preserves agent-specific artifacts appropriately

*Success*: Agent transitions smooth, context relevant

---

**Scenario D: Session Degradation**

*Context*: Very long session with 5+ compactions

1. User has been in session for weeks (rare but possible)
2. Session has 5 compactions already
3. Footer shows warning: "⚠️ 5 compactions - Consider export/import"
4. User checks: `opencode context history`
5. Sees compaction timeline with token savings
6. User exports knowledge and starts fresh session
7. Imports knowledge, continues with 0 compactions

*Success*: System guides user to prevent degradation

---

## 4. Functional Requirements

### 4.1 Boundary Rule System (CRITICAL)

**FR-1.1: CompactionEvent Structure**
- Must have dedicated event type: `compaction-result`
- Must store metadata:
  - `boundaryMessageId`: ID of last user message before compaction
  - `messagesCompacted`: Count of messages compacted
  - `tokensBeforeCompaction`: Token count before
  - `tokensAfterCompaction`: Token count after
  - `trigger`: `"manual"` or `"auto"`
  - `layer`: `"prune" | "summarize" | "handoff" | "full"`
  - `summary`: Generated summary text
  - `customInstruction`: Optional user focus directive
- Must be stored in session storage

**FR-1.2: Boundary-Based Session Loading**
- When loading session, find latest CompactionEvent
- Extract `boundaryMessageId` from event
- Load ONLY messages after boundary + compaction message itself
- Ensures stable context size across multiple compactions

**FR-1.3: Token Counting**
- Accurate token counting for OpenAI models (tiktoken)
- Accurate token counting for Anthropic models (anthropic-tokenizer)
- Fallback: character-based estimation (char_count / 4)
- Cache counts per message to avoid recomputation
- Expose `Token.count(text)` utility function

### 4.2 Multi-Layer Compaction System

**FR-2.1: Layer 1 - Pruning (Already Implemented)**
- Threshold: 80-88% of context limit
- Action: Remove old tool outputs, replace with `[Old tool result content cleared]`
- Protection: Recent 40K tokens never pruned
- Minimum savings: 20K tokens (skip if less)
- Protected tools: `["skill"]` outputs preserved
- Fast: Completes in <1s

**FR-2.2: Layer 2 - Summarization**
- Threshold: 88-95% of context limit
- Action: Generate conversation summary using LLM
- Preservation: Recent 40-60K tokens + summary
- Summary length: ~2-5K tokens (configurable)
- Agent: Uses `compaction` agent with specialized prompt
- Duration: 5-10s depending on history size

**FR-2.3: Layer 3 - Cross-Agent Handoff (Future Phase)**
- Threshold: When switching primary agent + context high
- Action: Agent-specific knowledge extraction
- Preservation: Agent artifacts (code diffs, analysis, plans)
- Integration: Coordinates with agent system

**FR-2.4: Layer 4 - Full Compaction (Emergency)**
- Threshold: >95% of context limit
- Action: Aggressive summarization + pruning
- Warning: Shows user warning before executing
- Last resort: Only if Layers 1-2 failed to create space

**FR-2.5: Layer Selection Logic**
```typescript
function selectLayer(usage: number): Layer {
  if (usage < 0.88) return "prune"      // 80-88%
  if (usage < 0.95) return "summarize"  // 88-95%
  return "full"                          // 95%+
}
```

### 4.3 CLI Commands

**FR-3.1: Manual Compaction**
```bash
opencode compact [sessionID]
  --dry-run               # Preview without executing
  --focus="instruction"   # Custom preservation instruction
  --layer=[prune|summarize|full]  # Force specific layer
  
# Examples:
opencode compact --focus="Preserve API design decisions"
opencode compact --dry-run
opencode compact session-abc123 --layer=summarize
```

**FR-3.2: Context Status**
```bash
opencode context status [sessionID]

# Output:
╭─ Context Status ─────────────────╮
│ Tokens: 156,234 / 200,000 (78%) │
│ Messages: 142                     │
│ Compactions: 1                    │
│ Last: 2 hours ago (Layer 2)      │
│ Prunable: ~18K tokens             │
│ Next: Layer 2 at 176K (88%)      │
╰───────────────────────────────────╯
```

**FR-3.3: Context Inspection**
```bash
opencode context inspect [sessionID]

# Detailed output:
Session: session-abc123
Created: 2026-01-20 14:30:00
Last Active: 2026-01-23 12:00:00

Token Usage:
  Total: 156,234 / 200,000 (78.1%)
  System: 2,450 (1.2%)
  User: 58,320 (29.2%)
  Assistant: 82,100 (41.1%)
  Tool Results: 13,364 (6.7%)

Message Breakdown:
  User: 45 messages
  Assistant: 46 messages
  Compaction Events: 1

Compaction History:
  [1] 2026-01-22 16:45:00 - Layer 2 (Auto)
      Before: 178,450 tokens → After: 98,230 tokens
      Saved: 80,220 tokens (44.9%)

Protected Messages: 2 pinned
```

**FR-3.4: Compaction History**
```bash
opencode context history [sessionID]

# Output:
Compaction History (3 total)

[3] 2026-01-23 10:30:00 - Layer 2 (Manual)
    Before: 182,100 tokens → After: 102,450 tokens
    Saved: 79,650 tokens (43.7%)
    Focus: "Preserve database schema decisions"

[2] 2026-01-22 18:20:00 - Layer 1 (Auto)
    Before: 165,800 tokens → After: 142,300 tokens
    Saved: 23,500 tokens (14.2%)
    
[1] 2026-01-22 16:45:00 - Layer 2 (Auto)
    Before: 178,450 tokens → After: 98,230 tokens
    Saved: 80,220 tokens (44.9%)

Total Saved: 183,370 tokens
```

**FR-3.5: Pin System**
```bash
opencode context pin <messageID> [--note="reason"]
opencode context unpin <messageID>
opencode context pins list [sessionID]

# Examples:
opencode context pin msg-789 --note="Critical API design"
opencode context unpin msg-789
opencode context pins list
```

**FR-3.6: Export/Import**
```bash
opencode context export <filename> [--format=structured|raw]
opencode context import <filename> [--session=sessionID]

# Structured export (default):
opencode context export session-summary.json

# Raw export (full backup):
opencode context export session-backup.json --format=raw

# Import into new session:
opencode context import session-summary.json
```

**FR-3.7: Session Resume**
```bash
opencode context resume [sessionID] [--deep-analysis]

# Quick sync (~10s):
opencode context resume session-abc123

# Deep analysis (2-5 min):
opencode context resume session-abc123 --deep-analysis
```

**FR-3.8: Auto-Compaction Toggle**
```bash
opencode autocompact [on|off]

# Examples:
opencode autocompact off  # Disable auto-compaction
opencode autocompact on   # Enable auto-compaction (default)
```

### 4.4 UI/UX Requirements

**FR-4.1: Footer Integration**
- Must display in TUI footer (packages/opencode/src/cli/cmd/tui/routes/session/footer.tsx)
- Show token count: `156K / 200K (78%)`
- Color coding:
  - Green: <75% usage
  - Yellow: 75-90% usage
  - Red: >90% usage
- Show last compaction time: `Last compact: 2h ago`
- Update in real-time (on each message)

**FR-4.2: Degradation Warnings**
- At 3 compactions: Show warning: `⚠️ 3 compactions - Context may degrade`
- At 5 compactions: Strong warning: `⚠️ 5 compactions - Consider export/import`
- At 7+ compactions: Critical: `🔴 7+ compactions - Export recommended`

**FR-4.3: Pinned Message Indicators**
- Pinned messages show 📌 icon in UI
- Hover shows pin note (if provided)
- Compaction skips pinned messages visually

### 4.5 Configuration System

**FR-5.1: Config Schema**
```yaml
compaction:
  # Core settings
  auto: true                      # Auto-compact on overflow
  prune: true                     # Enable Layer 1 pruning
  
  # Thresholds (0.0 - 1.0)
  pruneThreshold: 0.80            # Trigger Layer 1 at 80%
  summarizeThreshold: 0.88        # Trigger Layer 2 at 88%
  emergencyThreshold: 0.95        # Trigger Layer 4 at 95%
  
  # Protection
  protectRecent: 40000            # Recent tokens to protect
  pruneMinimum: 20000             # Min savings to prune
  
  # Model (optional - defaults to user's model)
  model:
    providerID: "openai"
    modelID: "gpt-3.5-turbo"
  
  # Features
  hooks: false                    # Enable compaction hooks (ecosystem)
  autoLogger: false               # Auto-log session changes
  degradationWarnings: true       # Show warnings at 3+ compactions
```

**FR-5.2: Config Loading**
- Load from `.opencode/config.toml` (project-level)
- Merge with `~/.opencode/config.toml` (user-level)
- Project config takes precedence

### 4.6 Agent-Aware Compaction

**FR-6.1: Agent-Specific Prompts**
- Each agent can have specialized compaction prompt
- Path: `packages/opencode/src/agent/prompt/{agent}-compaction.txt`
- Fallback: Generic `compaction.txt` if agent-specific doesn't exist

**FR-6.2: Default Agent Prompts**
- `build` agent: Preserve code diffs, file changes, test results
- `plan` agent: Preserve requirements, constraints, task breakdowns
- `explore` agent: Preserve key findings, file structure insights
- Generic fallback: Preserve decisions, action items, blockers

**FR-6.3: Custom Agent Support**
- User-defined agents inherit generic compaction
- Can override via config:
  ```yaml
  agent:
    my_agent:
      compaction_prompt: "path/to/prompt.txt"
  ```

### 4.7 Session Continuity

**FR-7.1: Session Index**
- Store `SESSION_INDEX.json` at `.opencode/SESSION_INDEX.json`
- Structure:
  ```json
  {
    "version": "1.0",
    "project": "/path/to/project",
    "sessions": [
      {
        "id": "session-abc123",
        "created": 1706025600000,
        "lastActive": 1706198400000,
        "title": "Implement user authentication",
        "compactionCount": 2,
        "tokenCount": 142500,
        "messageCount": 89
      }
    ],
    "todos": {
      "session-abc123": [
        { "id": 1, "content": "Implement JWT validation", "status": "completed" },
        { "id": 2, "content": "Add rate limiting", "status": "in_progress" }
      ]
    }
  }
  ```

**FR-7.2: Auto-Logger**
- On session start: Log to index
- On session end: Update lastActive
- On compaction: Increment compactionCount
- On todo change: Snapshot todos

**FR-7.3: Quick Sync**
- Load session index (~10ms)
- Load last compaction summary (~100ms)
- Restore active todos (~50ms)
- Total: <200ms for quick resume

**FR-7.4: Deep Analysis (Optional)**
- Review last N session messages (configurable, default 50)
- Drift detection: Compare current state vs. last session
- Risk assessment: Identify potential issues
- Takes 2-5 minutes, user opt-in

---

## 5. Non-Functional Requirements

### 5.1 Performance

**NFR-1.1: Compaction Speed**
- Layer 1 (prune): <1 second
- Layer 2 (summarize): <10 seconds for 200 messages
- Layer 3 (handoff): <15 seconds
- Layer 4 (full): <20 seconds

**NFR-1.2: Token Counting**
- Accurate within ±5% of actual token usage
- Cached counts to avoid recomputation
- <100ms per session for full count

**NFR-1.3: Session Loading**
- With boundary rule: <500ms for 1000+ message sessions
- Without compaction: <200ms for typical sessions
- Quick sync: <200ms

### 5.2 Reliability

**NFR-2.1: Data Integrity**
- Compaction must never corrupt session data
- Failed compaction must rollback cleanly
- Session must be recoverable after crashes

**NFR-2.2: Idempotency**
- Running compaction twice should be safe
- Re-loading session should give same result
- Export/import round-trip preserves data

**NFR-2.3: Error Handling**
- Compaction failures don't break session
- User notified with clear error message
- Diagnostic bundle created for debugging

### 5.3 Usability

**NFR-3.1: Transparency**
- Users understand what compaction does
- Clear feedback during compaction (progress indicator)
- Compaction events visible in history

**NFR-3.2: Predictability**
- Auto-compaction thresholds clear and documented
- Warnings before emergency compaction
- Dry-run preview before manual compaction

**NFR-3.3: Recoverability**
- Can export session before compaction
- Can inspect compaction history
- Can disable auto-compaction if needed

### 5.4 Compatibility

**NFR-4.1: Backward Compatibility**
- Existing sessions continue working
- Old-style compactions auto-migrate on load
- Migration logged but non-intrusive

**NFR-4.2: Storage Compatibility**
- Works with current Storage API (key-value)
- No NDJSON requirement (nice-to-have, not required)
- Can extend to NDJSON in future without breaking changes

### 5.5 Security & Privacy

**NFR-5.1: Local Storage**
- All data stays local (no cloud sync)
- Session exports are plain JSON (user controls sharing)

**NFR-5.2: Sensitive Data**
- Compaction respects existing permission system
- No logging of sensitive data (env vars, secrets)

---

## 6. Technical Constraints

### 6.1 OpenCode Architecture

- **Storage**: Must use existing `Storage.write/read/list/delete` API
- **Agent System**: Must integrate with `Agent.get()` and agent prompts
- **CLI**: Commands must follow existing patterns in `packages/opencode/src/cli/cmd/`
- **TUI**: Footer updates must integrate with existing TUI components
- **Config**: Must extend `Config.get()` schema

### 6.2 Dependencies

- **Token Counting**: May require adding `tiktoken` or `anthropic-tokenizer` deps
- **No New LLM Calls**: Use existing `generateText` patterns from `ai` SDK
- **Storage Format**: Must remain compatible with current key-value storage

### 6.3 Testing

- Must include unit tests for boundary rule logic
- Must include integration tests for multi-compaction scenarios
- Must include CLI command tests
- Target: >80% coverage for compaction code

---

## 7. Migration & Rollout

### 7.1 Existing Session Migration

**Problem**: Existing sessions have old-style compactions (assistant message with `summary: true` flag)

**Solution**:
- Detect old-style compactions on session load
- Create CompactionEvent retroactively with best-guess boundary
- Log migration to console (one-time notification)
- Mark session as migrated to avoid re-migration

**Migration Logic**:
```typescript
async function migrateOldCompaction(msg: MessageV2.Assistant) {
  if (msg.summary && !hasCompactionEvent(msg)) {
    await Session.addPart({
      type: "compaction-result",
      summary: "[Migrated] Previous compaction",
      boundaryMessageId: msg.parentID, // Best guess
      messagesCompacted: 0,
      tokensBeforeCompaction: 0,
      tokensAfterCompaction: 0,
      trigger: "auto",
      layer: "summarize",
    })
  }
}
```

### 7.2 Rollout Phases

**Phase 1: Foundation (Week 1-2)** - 5 iterations
- Implement CompactionEvent + boundary rule
- Fix critical exponential growth bug
- Add token counting utilities
- Separate layer system
- Migration for existing sessions
- **Deliverable**: Stable multi-compaction support

**Phase 2: User Control (Week 3)** - 4 iterations
- Implement CLI commands (compact, status, inspect, history)
- Add footer UI updates
- Auto-compaction toggle
- **Deliverable**: User visibility and control

**Phase 3: Advanced Features (Week 4)** - 4 iterations
- Session continuity (SESSION_INDEX.json)
- Pin/unpin system
- Export/import
- **Deliverable**: Knowledge preservation

**Phase 4: Polish (Week 5)** - 4 iterations
- Agent-specific prompts
- Observability hooks
- Comprehensive test suite
- **Deliverable**: Production-ready

**Total**: 17 iterations, ~5 weeks

### 7.3 Risk Mitigation

**Risk 1**: Breaking existing sessions
- **Mitigation**: Auto-migration on load + extensive testing

**Risk 2**: Performance degradation
- **Mitigation**: Benchmark before/after, optimize token counting

**Risk 3**: User confusion
- **Mitigation**: Clear documentation, dry-run mode, verbose output

---

## 8. Open Questions

### 8.1 For User Decision

1. **Priority**: Ship Phase 1 immediately (fix critical bug) or wait for full implementation?
2. **Agent Prompts**: Should we create agent-specific compaction prompts for all agents or just generic?
3. **Storage Format**: Is moving to NDJSON a priority or can we stick with key-value?
4. **UI Placement**: Besides footer, where else should context status be visible?
5. **Export Format**: JSON only or also support Markdown exports?

### 8.2 Technical Decisions Needed

1. **Token Library**: Add `tiktoken` as dependency or use character-based estimation?
2. **Compaction Model**: Default to user's model or dedicated cheaper model (gpt-3.5-turbo)?
3. **Session Index**: Store in project `.opencode/` or user home `~/.opencode/`?
4. **Hooks System**: Implement compaction hooks immediately or defer to ecosystem phase?

---

## 9. References

- **Original Spec**: `/Users/rna/Desktop/CONCEPTUAL/comparison/context-compaction/spec.md`
- **OpenCode Storage**: `packages/opencode/src/storage/storage.ts`
- **OpenCode Agent System**: `packages/opencode/src/agent/agent.ts`
- **OpenCode Compaction**: `packages/opencode/src/session/compaction.ts`
- **Spec-Architect Skill**: `/Users/rna/.rovodev/skills/spec-architect/skill.md`

---

## 10. Approval

This requirements document serves as the foundation for the technical specification. Once approved, we'll proceed to create:
1. `spec.md` - Detailed technical design
2. `tasks.md` - Implementation breakdown

**Status**: ⏳ Awaiting user approval

---

**Document Version**: 1.0  
**Last Updated**: 2026-01-23 12:08:09
