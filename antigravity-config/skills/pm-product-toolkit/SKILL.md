---
name: pm-product-toolkit
description: Structured Product Management toolkit for Web3/Crypto trading products (DEX, Perp, Wallet, Meme Trading, TradFi/Crypto). Use when writing or reviewing PRDs, breaking down features into user stories/edge cases, conducting product strategy analysis, or refining stakeholder communication.
---

# PM Product Toolkit (Web3 / Trading)

## Core Principles (Anti-Slop Rules)
1. **Conclusion First**: Start every deliverable with the core decision, recommendation, or TL;DR. No filler intros.
2. **Concrete Over Generic**: Never write vague statements like "improve user experience" or "optimize performance". Always specify the exact metric, user action, or state transition (e.g., "reduce swap confirmation latency from 3 clicks to 1 click via session key").
3. **Trading-Native Edge Cases**: For any trading or wallet feature, explicitly check:
   - Slippage, price impact, MEV / front-running protection
   - Gas estimation, insufficient balance, RPC failure, pending/stuck tx states
   - Liquidation, funding rate spikes, ADL, margin call thresholds (for Perp)
   - Token safety: honeypot, freeze/mint authority, low liquidity warnings (for Meme/Spot)
4. **Language**: Default to Chinese prose while keeping standard industry terms in English (DEX, Perp, TVL, OI, Slippage, PRD, KPI, etc.).

## Workflows

### 1. PRD Drafting & Feature Spec
When asked to write a PRD or feature spec, use this structure:
- **1. Background & Goal**: What problem are we solving? What is the target metric (North Star + Guardrail metrics)?
- **2. User Scenarios & Core Flow**: Step-by-step happy path (use Mermaid `flowchart` or numbered steps).
- **3. Functional Requirements**: Structured table (`Module | Requirement | Priority (P0/P1/P2) | Acceptance Criteria`).
- **4. Edge Cases & Risk Controls**: Failure states, empty states, extreme market volatility handling, security/compliance checks.
- **5. Data & Tracking Events**: Key funnel events to instrument (`event_name`, `trigger`, `key_properties`).
- **6. Open Questions**: Explicit decisions needed from Engineering, Design, or Risk/Compliance.

### 2. PRD / Proposal Review
When reviewing an existing PRD or idea:
- **Verdict**: Ship / Revise / Rethink (1-sentence reason).
- **Critical Gaps (P0)**: Missing edge cases, broken incentives, or unverified assumptions.
- **Scope Creep / Simplification**: What can be cut from v1 without hurting the core hypothesis?
- **Sharp Questions**: 3–5 tough questions for the author.

### 3. Strategy & Trade-off Analysis
When comparing product directions or design trade-offs:
- Always present a **Decision Matrix** comparing options across: User Value, Revenue/Retention Impact, Eng Cost, Risk/Compliance, and Time-to-Market.
- End with a clear **Recommended Option** and the exact condition under which you would switch to Option B.
