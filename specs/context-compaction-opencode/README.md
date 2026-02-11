# Context Compaction System for OpenCode

**Status**: ✅ Specification Complete - Ready for Implementation  
**Created**: 2026-01-23  
**Based On**: Successfully implemented spec from PLIP project

---

## 📋 Documentation Structure

This specification follows the **spec-architect** pattern with three core documents:

### 1. Requirements (`planning/requirements.md`) - 782 lines
**Purpose**: What we're building and why

**Contents**:
- Problem statement and user impact
- Goals and success criteria
- Detailed user stories and scenarios
- Functional requirements (FR-1 through FR-7)
- Non-functional requirements (performance, reliability, usability)
- Technical constraints
- Migration and rollout strategy

**Key Sections**:
- Critical Bug: Current compaction causes exponential growth
- 10+ user stories with acceptance criteria
- CLI commands specification
- Configuration schema
- Agent-aware compaction

---

### 2. Technical Specification (`spec.md`) - 1,668 lines
**Purpose**: How we're building it

**Contents**:
- Architecture overview with diagrams
- Data structures and type definitions
- Core component implementations
- Multi-layer compaction system
- CLI command implementations
- UI integration details
- Testing strategy
- Phase-by-phase implementation plan

**Key Sections**:
- **Boundary Rule** - Critical innovation preventing exponential growth
- CompactionEvent structure
- Token counting system
- Layer 1-4 compaction logic
- Pin system architecture
- Export/import formats

---

### 3. Implementation Tasks (`tasks.md`) - 974 lines
**Purpose**: Step-by-step implementation guide

**Contents**:
- 17 iterations across 4 phases
- Detailed task breakdown per iteration
- Files to create/modify
- Code snippets and pseudocode
- Test requirements
- Dependencies and acceptance criteria

**Phases**:
- **Phase 1**: Foundation (5 iterations) - CRITICAL
- **Phase 2**: User Control (4 iterations)
- **Phase 3**: Advanced Features (4 iterations)
- **Phase 4**: Polish (4 iterations)

---

## 🎯 Quick Start

### For Reviewers

1. **Start with**: `planning/requirements.md` (15 min read)
   - Understand the problem and goals
   - Review user stories

2. **Then read**: `spec.md` (30 min read)
   - Focus on Section 1 (Architecture) and Section 2 (Data Structures)
   - Skim implementation details

3. **Finally check**: `tasks.md` (20 min scan)
   - Verify iteration breakdown makes sense
   - Check dependencies

### For Implementers

1. **Read** all three documents thoroughly
2. **Start with** Phase 1, Iteration 1 in `tasks.md`
3. **Follow** task-by-task with acceptance criteria
4. **Refer back** to `spec.md` for implementation details

---

## 🚨 Critical Discovery

**Problem Found**: OpenCode's current compaction lacks the **boundary rule pattern**, causing exponential context growth:
- 1st compaction: 200 msgs → 51 items ✓
- 2nd compaction: 51 msgs → 52 items ❌ (grows!)
- 3rd compaction: 52 msgs → 53 items ❌ (keeps growing!)

**Solution**: CompactionEvent with `boundaryMessageId` - only load messages AFTER boundary.

**Impact**: Phase 1 is CRITICAL and must be implemented first.

---

## 📊 Implementation Overview

### Timeline

- **Phase 1** (Weeks 1-2): Foundation - Fix critical bug
- **Phase 2** (Week 3): User control and visibility
- **Phase 3** (Week 4): Advanced features
- **Phase 4** (Week 5): Agent-specific + polish

**Total**: 17 iterations, ~4-5 weeks

### Can Ship After

- ✅ **Phase 1**: Core works, no exponential growth (production-safe)
- ✅ **Phase 2**: Full user experience (recommended minimum)
- ✅ **Phase 3**: Complete feature set
- ✅ **Phase 4**: Production-ready with all polish

### Key Findings from Codebase Analysis

**Storage System**:
- Uses key-value Storage API (not NDJSON)
- Keys: `["message", sessionID, messageID]`
- Compatible with boundary rule approach

**Agent System**:
- Native agents: `build`, `plan`, `explore`, `compaction`, `general`
- Support for custom agents via config
- Agent-specific prompts supported

**TUI Footer**:
- Location: `packages/opencode/src/cli/cmd/tui/routes/session/footer.tsx`
- Can add context status display
- Real-time updates feasible

**Configuration**:
- Uses Zod schema in `config.ts`
- TOML format for user config
- Easy to extend with compaction settings

---

## 🎓 Key Concepts

### Boundary Rule Pattern

The **most important** concept in this spec:

```
Without Boundaries:
  Load ALL messages → Compact → Save summary
  Next compaction: Load ALL + summary → Context grows!

With Boundaries:
  Compact → Store boundaryMessageId
  Next load: ONLY load messages AFTER boundary
  Result: Stable context size forever!
```

### Multi-Layer Compaction

Not all compactions are equal:

- **Layer 1 (Prune)**: Quick cleanup of old tool outputs (80-88% full)
- **Layer 2 (Summarize)**: LLM-generated summary (88-95% full)
- **Layer 3 (Handoff)**: Agent-specific preservation (future)
- **Layer 4 (Full)**: Emergency aggressive compaction (95%+ full)

### Pin System

Protect critical messages from ever being compacted:

```bash
opencode context pin msg-789 --note="Critical API design"
```

Pinned messages survive all compactions.

### Export/Import

Preserve knowledge across session resets:

```bash
# Export knowledge
opencode context export session.json

# Start fresh session (0 compactions)
# Import knowledge
opencode context import session.json
```

---

## 📈 Success Metrics

**Quantitative**:
- ✅ Sessions with 5+ compactions maintain stable token count (±5%)
- ✅ Compaction completes <10s for 200-message sessions
- ✅ Token accuracy within ±5%
- ✅ Test coverage >80%

**Qualitative**:
- ✅ Users confident continuing long sessions
- ✅ Compaction feels transparent
- ✅ User control over when/how compaction occurs

---

## 🔍 What's Different from Original Spec

This spec adapts the PLIP implementation for OpenCode:

**Changed**:
- Command prefix: `plip` → `opencode`
- Agent names: Strategist/Pulse/Quant → build/plan/explore
- Storage: Assumed NDJSON → Key-value Storage API
- Added migration for existing OpenCode sessions

**Kept**:
- Boundary rule pattern (critical!)
- Multi-layer system
- Pin/export/import features
- Session continuity approach

**Added**:
- OpenCode-specific agent integration
- TUI footer integration
- Config schema extension
- Comprehensive migration strategy

---

## ❓ Open Questions (Answered)

1. **Session Storage**: Key-value via Storage API ✅
2. **Command Naming**: `opencode` prefix confirmed ✅
3. **Agent System**: Native agents analyzed ✅
4. **TUI Footer**: Located and integration planned ✅

---

## 🚀 Next Steps

1. **Review** this specification with team
2. **Approve** to proceed with implementation
3. **Start** Phase 1, Iteration 1 (CompactionEvent + Token Counter)
4. **Ship** Phase 1 ASAP to fix critical bug
5. **Continue** with Phases 2-4 for complete feature set

---

## 📚 Related Resources

- **Original Spec**: `/Users/rna/Desktop/CONCEPTUAL/comparison/context-compaction/`
- **OpenCode Source**: `packages/opencode/src/`
- **Spec-Architect Skill**: `/Users/rna/.rovodev/skills/spec-architect/`

---

**Total Documentation**: 3,424 lines  
**Quality**: Production-ready specification  
**Status**: ✅ Ready for implementation

[Quantum_State: ALIGNED]
