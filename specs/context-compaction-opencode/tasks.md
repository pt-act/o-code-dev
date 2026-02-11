# Context Compaction System - Implementation Tasks

## Document Information
- **Feature**: Context Compaction System for OpenCode
- **Status**: Ready for Implementation
- **Created**: 2026-01-23
- **Requirements**: See `planning/requirements.md`
- **Specification**: See `spec.md`

---

## Implementation Overview

**Total**: 17 iterations across 4 phases  
**Critical Path**: Phase 1 (5 iterations) - Fixes exponential growth bug  
**Estimated Time**: 4-5 weeks

---

## Phase 1: Foundation (CRITICAL) - 5 iterations

### Iteration 1: CompactionEvent Type + Token Counter

**Goal**: Create foundational data structures

**Files to Create**:
- `packages/opencode/src/session/compaction-event.ts`
- `packages/opencode/src/util/token.ts`

**Files to Modify**:
- `packages/opencode/src/session/message-v2.ts` (add CompactionEvent to Part union)

**Tasks**:

1. **Create CompactionEvent Type** (30 min)
   ```typescript
   // packages/opencode/src/session/compaction-event.ts
   - Define CompactionEvent schema with Zod
   - Include: type, summary, boundaryMessageId, metadata
   - Export CompactionEvent.create() helper
   ```

2. **Implement Token Counter** (1 hour)
   ```typescript
   // packages/opencode/src/util/token.ts
   - Token.count(text, providerID, modelID) with caching
   - Token.countMessage() for single message
   - Token.countSession() for full session
   - Character-based fallback estimation (length / 4)
   ```

3. **Update Message Types** (15 min)
   ```typescript
   // packages/opencode/src/session/message-v2.ts
   - Add CompactionEvent to Part union type
   - Export type properly
   ```

**Tests to Write** (4 tests):
- `compaction-event.test.ts`: Event serialization
- `token.test.ts`: Token counting accuracy (±5%)
- `token.test.ts`: Cache effectiveness
- `token.test.ts`: Session counting

**Acceptance Criteria**:
- ✅ CompactionEvent type exists and serializes correctly
- ✅ Token counting works with cache
- ✅ Accuracy within ±5% (character-based estimation acceptable)
- ✅ All tests pass

**Dependencies**: None

---

### Iteration 2: Boundary Rule Implementation

**Goal**: Implement boundary-based session loading

**Files to Modify**:
- `packages/opencode/src/session/message-v2.ts`

**Tasks**:

1. **Update filterCompacted() Function** (1 hour)
   ```typescript
   - Find latest CompactionEvent in message stream
   - Extract boundaryMessageId from event
   - Find boundary message in stream
   - Return: [compaction message] + [messages after boundary]
   - Reverse order (newest first)
   - Handle missing boundary gracefully
   ```

2. **Add Helper Functions** (30 min)
   ```typescript
   - hasCompactionEvent(message) - check if msg has compaction
   - getLatestCompactionEvent(messages) - find latest
   - findBoundaryIndex(messages, boundaryID) - locate boundary
   ```

**Tests to Write** (3 tests):
- `boundary-rule.test.ts`: Single compaction boundary
- `boundary-rule.test.ts`: Multiple compactions (stable size)
- `boundary-rule.test.ts`: Missing boundary fallback

**Acceptance Criteria**:
- ✅ filterCompacted() respects boundaries
- ✅ Multiple compactions maintain stable size
- ✅ Graceful fallback for missing boundaries
- ✅ All tests pass

**Dependencies**: Iteration 1

---

### Iteration 3: Layer System Refactoring

**Goal**: Separate pruning from summarization, add layer selection

**Files to Modify**:
- `packages/opencode/src/session/compaction.ts`

**Tasks**:

1. **Create pruneLayer() Function** (1 hour)
   ```typescript
   - Extract existing prune() logic
   - Add CompactionEvent creation with boundaryMessageId
   - Store event in session
   - Return CompactionEvent
   ```

2. **Create summarizeLayer() Function** (1.5 hours)
   ```typescript
   - Extract existing process() logic
   - Find protection boundary (protect recent N tokens)
   - Generate summary for messages before boundary
   - Create CompactionEvent with proper boundary
   - Store event in session
   - Return CompactionEvent
   ```

3. **Add Layer Selection Logic** (30 min)
   ```typescript
   - selectLayer(tokens, limit) function
   - Thresholds: 80-88% = prune, 88-95% = summarize, 95%+ = full
   - Read thresholds from config
   ```

**Tests to Write** (3 tests):
- `compaction-layers.test.ts`: Layer 1 creates event
- `compaction-layers.test.ts`: Layer 2 creates event with boundary
- `compaction-layers.test.ts`: Layer selection based on usage

**Acceptance Criteria**:
- ✅ Layer 1 and 2 separated
- ✅ Both create CompactionEvents with boundaries
- ✅ Layer selection logic works
- ✅ All tests pass

**Dependencies**: Iteration 2

---

### Iteration 4: Compaction Lifecycle

**Goal**: Implement 6-step lifecycle for safe compaction

**Files to Create**:
- `packages/opencode/src/session/compaction-lifecycle.ts`

**Files to Modify**:
- `packages/opencode/src/session/prompt.ts` (update auto-compaction trigger)

**Tasks**:

1. **Create CompactionLifecycle.execute()** (1.5 hours)
   ```typescript
   - Step 1: Pause session (SessionPrompt.cancel)
   - Step 2: Abort in-flight (handled by cancel)
   - Step 3: Wait 500ms for settle
   - Step 4: Call pruneLayer() or summarizeLayer()
   - Step 5: Session reload (automatic via filterCompacted)
   - Step 6: Resume if was busy (SessionPrompt.loop)
   ```

2. **Update Auto-Compaction Trigger** (30 min)
   ```typescript
   // In SessionPrompt.loop()
   - Check isOverflow()
   - Select layer with selectLayer()
   - Call CompactionLifecycle.execute() instead of inline compaction
   ```

**Tests to Write** (2 tests):
- `compaction-lifecycle.test.ts`: Full lifecycle executes
- `compaction-lifecycle.test.ts`: Session resumes after compaction

**Acceptance Criteria**:
- ✅ 6-step lifecycle prevents race conditions
- ✅ Auto-compaction uses lifecycle
- ✅ Sessions can continue after compaction
- ✅ All tests pass

**Dependencies**: Iteration 3

---

### Iteration 5: Configuration + Migration

**Goal**: Extend config schema and migrate existing sessions

**Files to Create**:
- `packages/opencode/src/session/migration.ts`

**Files to Modify**:
- `packages/opencode/src/config/config.ts`
- `packages/opencode/src/session/index.ts`

**Tasks**:

1. **Extend Config Schema** (30 min)
   ```typescript
   // packages/opencode/src/config/config.ts
   compaction: {
     auto: boolean (default: true)
     prune: boolean (default: true)
     pruneThreshold: number (default: 0.80)
     summarizeThreshold: number (default: 0.88)
     emergencyThreshold: number (default: 0.95)
     protectRecent: number (default: 40000)
     pruneMinimum: number (default: 20000)
     model?: { providerID, modelID }
     hooks: boolean (default: false)
     autoLogger: boolean (default: false)
     degradationWarnings: boolean (default: true)
   }
   ```

2. **Create Migration System** (1 hour)
   ```typescript
   // packages/opencode/src/session/migration.ts
   - CompactionMigration.needsMigration(sessionID)
   - CompactionMigration.migrateSession(sessionID)
   - Detect old summary: true messages without CompactionEvent
   - Create retroactive CompactionEvent with best-guess boundary
   - Log migration to console
   ```

3. **Auto-Migration on Load** (15 min)
   ```typescript
   // packages/opencode/src/session/index.ts
   - Check needsMigration() when loading session
   - Run migrateSession() if needed
   - One-time per session
   ```

**Tests to Write** (3 tests):
- `config.test.ts`: Compaction config loads correctly
- `migration.test.ts`: Detects old compactions
- `migration.test.ts`: Migrates successfully

**Acceptance Criteria**:
- ✅ Config schema extended
- ✅ Old sessions auto-migrate on load
- ✅ Migration logged but non-intrusive
- ✅ All tests pass

**Dependencies**: Iteration 4

---

**Phase 1 Deliverable**: 
✅ Stable multi-compaction support  
✅ Boundary rule prevents exponential growth  
✅ Existing sessions migrated  


---

## Phase 2: User Control - 4 iterations

### Iteration 6: Manual Compaction Command

**Goal**: Implement `opencode compact` command

**Files to Create**:
- `packages/opencode/src/cli/cmd/compact.ts`

**Files to Modify**:
- `packages/opencode/src/cli/cmd/cmd.ts` (register command)

**Tasks**:

1. **Create Compact Command** (2 hours)
   ```typescript
   - Parse arguments: sessionID (optional), --dry-run, --focus, --layer
   - Get current session if sessionID not provided
   - Load session and count tokens
   - Display current status
   - Select layer (or use --layer flag)
   - Confirm with user (skip if --dry-run)
   - Execute CompactionLifecycle.execute()
   - Display results (tokens saved, percentage)
   ```

2. **Add Command to Registry** (15 min)
   ```typescript
   // packages/opencode/src/cli/cmd/cmd.ts
   - Import compact command
   - Register with commander
   ```

**Tests to Write** (2 tests):
- `compact.test.ts`: Command runs successfully
- `compact.test.ts`: Dry-run shows preview without executing

**Acceptance Criteria**:
- ✅ `opencode compact` works
- ✅ `--dry-run` previews without changes
- ✅ `--focus` passes custom instruction
- ✅ `--layer` forces specific layer
- ✅ All tests pass

**Dependencies**: Phase 1 complete

---

### Iteration 7: Context Status Commands

**Goal**: Implement `opencode context status` and `inspect`

**Files to Create**:
- `packages/opencode/src/cli/cmd/context.ts`

**Tasks**:

1. **Create Context Command Group** (30 min)
   ```typescript
   - Create base command: opencode context
   - Set up subcommand structure
   ```

2. **Implement Status Subcommand** (1 hour)
   ```typescript
   - opencode context status [sessionID]
   - Count tokens with Token.countSession()
   - Calculate usage percentage
   - Display formatted box with:
     - Token count and percentage
     - Message count
     - Compaction count
     - Last compaction time
     - Prunable tokens estimate
     - Next threshold
   ```

3. **Implement Inspect Subcommand** (1.5 hours)
   ```typescript
   - opencode context inspect [sessionID]
   - Detailed breakdown:
     - Session metadata
     - Token usage by role (user, assistant, system, tool)
     - Token usage by type (text, tool-result, compaction)
     - Message breakdown
     - Compaction history with details
     - Protected messages (pins)
   ```

**Tests to Write** (2 tests):
- `context.test.ts`: Status command shows correct info
- `context.test.ts`: Inspect command shows detailed breakdown

**Acceptance Criteria**:
- ✅ `opencode context status` works
- ✅ `opencode context inspect` shows details
- ✅ Output formatted and readable
- ✅ All tests pass

**Dependencies**: Iteration 6

---

### Iteration 8: Context History + Autocompact Toggle

**Goal**: Implement compaction history and toggle command

**Files to Modify**:
- `packages/opencode/src/cli/cmd/context.ts`

**Files to Create**:
- `packages/opencode/src/cli/cmd/autocompact.ts`

**Tasks**:

1. **Implement History Subcommand** (1 hour)
   ```typescript
   - opencode context history [sessionID]
   - Load all messages
   - Find all CompactionEvents
   - Display timeline:
     - Timestamp
     - Layer used
     - Trigger (manual/auto)
     - Tokens before/after
     - Tokens saved (with percentage)
     - Custom instruction (if any)
   - Calculate total tokens saved across all compactions
   ```

2. **Create Autocompact Command** (45 min)
   ```typescript
   - opencode autocompact [on|off]
   - Read current config
   - Update compaction.auto setting
   - Save to user config
   - Display confirmation
   ```

**Tests to Write** (2 tests):
- `context.test.ts`: History shows all compactions
- `autocompact.test.ts`: Toggle persists setting

**Acceptance Criteria**:
- ✅ `opencode context history` shows timeline
- ✅ `opencode autocompact` toggles setting
- ✅ Setting persists across sessions
- ✅ All tests pass

**Dependencies**: Iteration 7

---

### Iteration 9: Footer UI Integration

**Goal**: Add context status to TUI footer

**Files to Modify**:
- `packages/opencode/src/cli/cmd/tui/routes/session/footer.tsx`

**Tasks**:

1. **Add Context Status Display** (2 hours)
   ```typescript
   - Create state for context status
   - Load on mount with Token.countSession()
   - Update every 5 seconds
   - Display: "📊 156K / 200K (78%)"
   - Color code: green <75%, yellow 75-90%, red >90%
   - Show compaction count if >0
   ```

2. **Add Degradation Warnings** (30 min)
   ```typescript
   - If compactions >= 3: "⚠️ 3 compactions"
   - If compactions >= 5: "🔴 Consider export/import"
   - Color: yellow for 3-4, red for 5+
   ```

3. **Handle Edge Cases** (30 min)
   ```typescript
   - Loading state while counting
   - Error handling if count fails
   - Fallback if model limit unknown
   ```

**Tests to Write** (1 test):
- `footer.test.tsx`: Context status renders correctly

**Acceptance Criteria**:
- ✅ Footer shows token count with color
- ✅ Warnings appear at correct thresholds
- ✅ Updates in real-time
- ✅ Graceful error handling
- ✅ Test passes

**Dependencies**: Iteration 8

---

**Phase 2 Deliverable**:  
✅ User visibility into context usage  
✅ Manual control over compaction  
✅ Visual feedback in UI  

---

## Phase 3: Advanced Features - 4 iterations

### Iteration 10: Session Continuity

**Goal**: Implement SESSION_INDEX.json and quick resume

**Files to Create**:
- `packages/opencode/src/session/session-index.ts`
- `packages/opencode/src/session/continuity.ts`
- `packages/opencode/src/cli/cmd/context-resume.ts`

**Tasks**:

1. **Create Session Index System** (1.5 hours)
   ```typescript
   // packages/opencode/src/session/session-index.ts
   - SessionIndex type definition
   - SessionIndex.load() - Load from storage
   - SessionIndex.save() - Save to storage
   - SessionIndex.addSession() - Register new session
   - SessionIndex.updateSession() - Update existing
   - SessionIndex.snapshotTodos() - Save todos
   ```

2. **Auto-Logger Hooks** (1 hour)
   ```typescript
   - On session start: Add to index
   - On session end: Update lastActive
   - On compaction: Increment compactionCount
   - On todo change: Snapshot todos
   - Config flag: compaction.autoLogger
   ```

3. **Resume Command** (1.5 hours)
   ```typescript
   - opencode context resume [sessionID] [--deep-analysis]
   - Quick sync mode (default):
     - Load session index
     - Display last active time
     - Load last compaction summary
     - Restore active todos
     - Total: <200ms
   - Deep analysis mode (opt-in):
     - Review last N messages
     - Drift detection
     - Risk assessment
     - Takes 2-5 minutes
   ```

**Tests to Write** (3 tests):
- `session-index.test.ts`: Index updates correctly
- `continuity.test.ts`: Quick sync restores state
- `continuity.test.ts`: Deep analysis runs

**Acceptance Criteria**:
- ✅ SESSION_INDEX.json maintained
- ✅ Todos persist across sessions
- ✅ Quick resume <200ms
- ✅ All tests pass

**Dependencies**: Phase 2 complete

---

### Iteration 11: Pin System

**Goal**: Implement message pinning to protect from compaction

**Files to Create**:
- `packages/opencode/src/session/pins.ts`

**Files to Modify**:
- `packages/opencode/src/cli/cmd/context.ts`
- `packages/opencode/src/session/compaction.ts`

**Tasks**:

1. **Create Pin Manager** (1 hour)
   ```typescript
   // packages/opencode/src/session/pins.ts
   - PinManager.pin(sessionID, messageID, note?)
   - PinManager.unpin(sessionID, messageID)
   - PinManager.list(sessionID)
   - PinManager.isPinned(sessionID, messageID)
   - Storage key: ["session_pins", sessionID]
   ```

2. **Pin Commands** (1 hour)
   ```typescript
   - opencode context pin <messageID> [--note="..."]
   - opencode context unpin <messageID>
   - opencode context pins list [sessionID]
   - Display pinned messages with notes and timestamps
   ```

3. **Integrate with Compaction** (45 min)
   ```typescript
   // packages/opencode/src/session/compaction.ts
   - In summarizeLayer(), check if message is pinned
   - Exclude pinned messages from compaction
   - Ensure pinned messages appear in filterCompacted()
   ```

4. **Degradation Warnings** (15 min)
   ```typescript
   - In footer.tsx or status command
   - Warning at 3 compactions
   - Strong warning at 5 compactions
   - Suggest export/import at 7+
   ```

**Tests to Write** (4 tests):
- `pins.test.ts`: Pin/unpin works
- `pins.test.ts`: List shows all pins
- `compaction.test.ts`: Pinned messages protected
- `footer.test.tsx`: Warnings shown at thresholds

**Acceptance Criteria**:
- ✅ Pin/unpin commands work
- ✅ Pinned messages never compacted
- ✅ Warnings guide users
- ✅ All tests pass

**Dependencies**: Iteration 10

---

### Iteration 12: Export System

**Goal**: Export session knowledge to structured format

**Files to Create**:
- `packages/opencode/src/session/export.ts`
- `packages/opencode/src/cli/cmd/export.ts`

**Tasks**:

1. **Create Export System** (2 hours)
   ```typescript
   // packages/opencode/src/session/export.ts
   - StructuredExport type (entities, decisions, constraints)
   - RawExport type (full session backup)
   - Export.structured(sessionID) - Extract knowledge
   - Export.raw(sessionID) - Full backup
   - Knowledge extraction:
     - Entities: files, people, products mentioned
     - Decisions: key decisions with rationale
     - Constraints: user requirements
     - Next steps: todos and action items
   ```

2. **Export Command** (1 hour)
   ```typescript
   - opencode context export <filename> [--format=structured|raw]
   - Default: structured format
   - Raw format: complete session backup
   - Save to JSON file
   - Display summary of what was exported
   ```

**Tests to Write** (2 tests):
- `export.test.ts`: Structured export creates valid JSON
- `export.test.ts`: Raw export preserves everything

**Acceptance Criteria**:
- ✅ Structured export extracts knowledge
- ✅ Raw export backs up full session
- ✅ Both formats valid JSON
- ✅ All tests pass

**Dependencies**: Iteration 11

---

### Iteration 13: Import System

**Goal**: Import session knowledge into fresh session

**Files to Create**:
- `packages/opencode/src/session/import.ts`
- `packages/opencode/src/cli/cmd/import.ts`

**Tasks**:

1. **Create Import System** (2 hours)
   ```typescript
   // packages/opencode/src/session/import.ts
   - Import.structured(filename) - Load knowledge
   - Import.raw(filename) - Restore full session
   - For structured import:
     - Create fresh session (0 compactions)
     - Create initial system message with knowledge
     - Set up entities, constraints, next steps
   - For raw import:
     - Restore all messages
     - Restore pins
     - Restore config
   ```

2. **Import Command** (1 hour)
   ```typescript
   - opencode context import <filename> [--session=sessionID]
   - Auto-detect format (structured vs raw)
   - Create new session or use specified
   - Load knowledge/messages
   - Display summary of what was imported
   ```

**Tests to Write** (2 tests):
- `import.test.ts`: Structured import loads into fresh session
- `import.test.ts`: Raw import preserves everything (round-trip test)

**Acceptance Criteria**:
- ✅ Import creates fresh session
- ✅ Knowledge preserved accurately
- ✅ Export/import round-trip works
- ✅ All tests pass

**Dependencies**: Iteration 12

---

**Phase 3 Deliverable**:  
✅ Session continuity across restarts  
✅ Pin system for critical messages  
✅ Export/import for knowledge preservation  

---

## Phase 4: Agent-Specific + Polish - 4 iterations

### Iteration 14: Agent-Specific Compaction Prompts (Part 1)

**Goal**: Create agent-specific compaction prompts

**Files to Create**:
- `packages/opencode/src/agent/prompt/build-compaction.txt`
- `packages/opencode/src/agent/prompt/plan-compaction.txt`
- `packages/opencode/src/agent/prompt/explore-compaction.txt`

**Tasks**:

1. **Build Agent Compaction Prompt** (45 min)
   ```
   Focus on preserving:
   - Code changes and file modifications
   - Test results and validation steps
   - Error messages and debugging context
   - Implementation decisions
   - Dependencies and setup steps
   ```

2. **Plan Agent Compaction Prompt** (45 min)
   ```
   Focus on preserving:
   - Requirements and user stories
   - Constraints and limitations
   - Task breakdowns and estimates
   - Dependencies and blockers
   - Architecture decisions
   ```

3. **Explore Agent Compaction Prompt** (45 min)
   ```
   Focus on preserving:
   - Key findings and insights
   - File structure discoveries
   - Pattern observations
   - Code examples referenced
   - Important file paths
   ```

**Tests to Write** (1 test):
- `agent-compaction.test.ts`: Agent-specific prompts load correctly

**Acceptance Criteria**:
- ✅ Three agent prompts created
- ✅ Prompts focus on agent-specific data
- ✅ Fallback to generic works
- ✅ Test passes

**Dependencies**: Phase 3 complete

---

### Iteration 15: Agent-Specific Integration (Part 2)

**Goal**: Integrate agent-specific prompts into compaction system

**Files to Modify**:
- `packages/opencode/src/session/compaction.ts`

**Tasks**:

1. **Update summarizeLayer()** (1 hour)
   ```typescript
   - Detect agent from last user message
   - Check for agent-specific prompt file
   - Load agent-specific prompt if exists
   - Fallback to generic compaction.txt
   - Pass agent context to summary generation
   ```

2. **Add Agent Prompt Selection** (30 min)
   ```typescript
   - selectAgentPrompt(agentName) function
   - Check: packages/opencode/src/agent/prompt/{agent}-compaction.txt
   - Return agent prompt or generic fallback
   - Cache loaded prompts
   ```

3. **Documentation** (30 min)
   ```markdown
   - Document how to create custom agent prompts
   - Explain preservation rules
   - Provide examples
   ```

**Tests to Write** (2 tests):
- `agent-compaction.test.ts`: Agent prompt selected correctly
- `agent-compaction.test.ts`: Generic fallback works

**Acceptance Criteria**:
- ✅ Agent-specific prompts used when available
- ✅ Generic fallback works
- ✅ Custom agent prompts supported
- ✅ All tests pass

**Dependencies**: Iteration 14

---

### Iteration 16: Observability Hooks

**Goal**: Add hooks for monitoring and debugging

**Files to Create**:
- `packages/opencode/src/session/compaction-hooks.ts`

**Files to Modify**:
- `packages/opencode/src/session/compaction-lifecycle.ts`
- `packages/opencode/src/bus/bus-event.ts`

**Tasks**:

1. **Create Compaction Events** (45 min)
   ```typescript
   // Add to bus-event.ts
   - "compaction.pre" - Before compaction starts
   - "compaction.post" - After compaction succeeds
   - "compaction.error" - If compaction fails
   ```

2. **Integrate Hooks** (1 hour)
   ```typescript
   // In compaction-lifecycle.ts
   - Emit compaction.pre before execution
   - Emit compaction.post with event details
   - Emit compaction.error on failure with diagnostic bundle
   - Config flag: compaction.hooks (default: false)
   ```

3. **Failure Report Bundles** (1 hour)
   ```typescript
   - On compaction.error, generate diagnostic bundle:
     - Last compaction event
     - Token counts
     - Error stack trace
     - Recent tool logs
     - Session metadata
   - Save to .opencode/diagnostic-{timestamp}.json
   - Log path to console
   ```

**Tests to Write** (2 tests):
- `hooks.test.ts`: Events emitted correctly
- `hooks.test.ts`: Diagnostic bundle created on error

**Acceptance Criteria**:
- ✅ Hooks enable ecosystem monitoring
- ✅ Failure bundles aid debugging
- ✅ Config flag controls hooks
- ✅ All tests pass

**Dependencies**: Iteration 15

---

### Iteration 17: Comprehensive Testing + Documentation

**Goal**: Complete test coverage and documentation

**Files to Create**:
- `packages/opencode/test/session/compaction-integration.test.ts`
- `packages/opencode/test/session/compaction-stress.test.ts`
- `docs/context-compaction.md`

**Tasks**:

1. **Integration Tests** (2 hours)
   ```typescript
   - Full workflow: create session → fill → compact → continue
   - Multi-compaction stability (5+ compactions)
   - Pin protection end-to-end
   - Export/import round-trip
   - Agent-specific compaction
   - Auto-compaction trigger
   - Manual compaction with all options
   ```

2. **Stress Tests** (1 hour)
   ```typescript
   - 10+ compactions in single session
   - Large sessions (500+ messages)
   - Rapid compaction succession
   - Edge cases: empty sessions, single message, etc.
   ```

3. **Documentation** (1.5 hours)
   ```markdown
   // docs/context-compaction.md
   - Overview and motivation
   - How boundary rule works (with diagram)
   - Layer system explanation
   - CLI commands reference
   - Configuration options
   - Agent-specific customization
   - Best practices
   - Troubleshooting
   - Examples
   ```

4. **Code Review Prep** (30 min)
   - Clean up temporary files
   - Add inline comments
   - Update CHANGELOG
   - Prepare PR description

**Tests to Write** (10+ tests):
- Integration tests (7 tests)
- Stress tests (3 tests)
- Edge case tests (3+ tests)

**Acceptance Criteria**:
- ✅ Test coverage >80% for compaction code
- ✅ All integration tests pass
- ✅ Stress tests pass
- ✅ Documentation complete
- ✅ Ready for review

**Dependencies**: Iteration 16

---

**Phase 4 Deliverable**:  
✅ Agent-aware compaction  
✅ Observability and debugging tools  
✅ Comprehensive tests  
✅ Production-ready  

---

## Summary

**Total Iterations**: 17  
**Total Estimated Time**: 4-5 weeks

**Critical Path**:
- Phase 1 (Iterations 1-5): Foundation - MUST do first
- Phase 2 (Iterations 6-9): User control - High priority
- Phase 3 (Iterations 10-13): Advanced features - Medium priority
- Phase 4 (Iterations 14-17): Polish - Can ship without, but recommended

**Can Ship After**:
- Phase 1: Core functionality works, no exponential growth
- Phase 2: Full user experience
- Phase 3: Complete feature set
- Phase 4: Production-ready with all polish

**Recommended Approach**:
1. Ship Phase 1 ASAP (fixes critical bug)
2. Follow with Phase 2 quickly (user value)
3. Phase 3 and 4 can be iterative releases

---

[End of Tasks]
