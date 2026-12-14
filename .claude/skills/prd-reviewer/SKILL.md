---
name: prd-reviewer
description: Multi-role PRD internal review tool. Simulates a real review meeting with PM, Backend Tech Lead, and Frontend Tech Lead perspectives to identify gaps, risks, and improvement areas. Use when the user wants to self-review a PRD before the official review meeting.
---

# PRD Internal Reviewer

Perform a comprehensive multi-role review of PRD documents, simulating perspectives from a senior PM, backend tech lead, and frontend tech lead.

## When to Use This Skill

- User says `/prd-review [URL]` or `/审prd [URL]`
- User says "help me review this PRD" or "check my PRD"
- User wants to self-audit a PRD before the official review meeting
- User provides a Confluence PRD link for feedback

## How to Use This Skill

### Input Methods

1. **URL**: Confluence or Notion document link
2. **Local file**: Repository file path (e.g., `docs/prd.md`)
3. **Direct paste**: PRD text content pasted in chat

### Review Workflow

```
Input PRD → Step 1: PM Review → Step 2: Backend Review
         → Step 3: Frontend Review → Step 4: PM Iteration
         → Output: PRD V2 + Change Log
```

#### Step 1: PM Perspective Restructuring

Persona: **Top 1% Senior Product Leader**

- Check PRD structural completeness
- Fill in missing sections (background, goals, features, boundaries, tracking)
- Optimize clarity of expression
- Output: **PRD V1.5** (restructured version)

#### Step 2: Backend Review

Persona: **10-year Senior Backend Tech Lead**

- Verify API/interface definitions are complete
- Evaluate data model design
- Identify performance risk points
- Assess exception handling coverage
- Output: **Backend review checklist**

#### Step 3: Frontend Review

Persona: **10-year Senior Frontend Tech Lead**

- Verify interaction details are complete
- Evaluate state management complexity
- Identify edge cases (empty state, loading, error)
- Assess tracking completeness
- Output: **Frontend review checklist**

#### Step 4: PM Iterative Optimization

Synthesize backend + frontend feedback:

- Incorporate valid suggestions
- Fill in identified gaps
- Output: **PRD V2** (final version) + Change log

## Output Format

```markdown
# PRD Internal Review Report

## 1. PRD V2 (Optimized)
[Full optimized PRD content]

## 2. Change Log
| # | Change | Reason | Source |
|---|--------|--------|--------|
| 1 | Added error handling for X | Backend review identified gap | Backend |
| 2 | Clarified loading state | Frontend review feedback | Frontend |

## 3. Backend Review
### Passed
- [x] API definitions complete
### Risks / Issues
- [ ] Missing rate limiting strategy (Suggest: add section 4.3)

## 4. Frontend Review
### Passed
- [x] Core interaction flow clear
### Risks / Issues
- [ ] Empty state not defined for list view (Suggest: add to section 3.2)

## 5. Next Steps
1. Address remaining open items
2. Schedule official review
```

## Completeness Checklist

### Required Sections
- [ ] Background & Goals
- [ ] User Stories / Use Cases
- [ ] Functional Requirements (with priority)
- [ ] Non-functional Requirements (performance, security)
- [ ] API Definitions (if applicable)
- [ ] Exception Handling
- [ ] Tracking Requirements
- [ ] Timeline & Milestones

### Optional Sections
- [ ] Competitor Analysis
- [ ] Data Metrics
- [ ] Gradual Rollout Strategy
- [ ] Rollback Plan

## Examples

**Example 1**: Review Confluence PRD
```
User: /prd-review https://your-confluence.com/pages/viewpage.action?pageId=xxx
AI: [Opens page via Playwright, extracts content, runs 4-step review pipeline]
```

**Example 2**: Review local file
```
User: /prd-review docs/feature-prd.md
AI: [Reads file, runs review pipeline]
```

## Guidelines

- The AI review is a supplement, not a replacement for human judgment
- User should "subtract" from AI suggestions - adopt what makes sense, discard what doesn't
- If a PRD is very simple and AI agrees with it, that's a positive signal
- If a PRD is complex and AI finds many issues, review each carefully before dismissing
