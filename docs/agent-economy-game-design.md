# Agent-Driven Economy Game — Design Document (Working)

## Core Concept

A persistent multiplayer economy simulation where the game is too complex for humans to play directly. Instead, players configure, strategize with, and deploy AI agents to run their businesses. The player's skill is in strategic thinking, agent configuration, and adaptation — not execution.

The game is built **token-native** — the real game is a state machine of relational data (graphs, tables, entities, relationships). A visual layer on top translates that into something humans can perceive and enjoy. Agents interact with structured observations and action spaces, not spatial/visual information.

---

## World Foundation

### NPC Economy as Baseline

- The world runs a fully functional economy with zero players. NPC corporations handle all sectors — extraction, manufacturing, logistics, retail, services.
- NPCs follow rational but simple, predictable strategies. They're beatable but maintain economic stability.
- Players don't build the economy — they **disrupt** an existing one by inserting themselves and outcompeting NPCs.
- NPCs act as economic stem cells: if a player leaves or a sector collapses, NPCs slowly backfill to maintain baseline function.
- NPCs anchor price discovery — baseline market prices exist before any player touches anything.
- NPC identity should have some ambiguity — not obviously labeled, so players can't trivially distinguish NPC businesses from quiet player operations.

### Tick-Based Simulation

- World updates on a fixed tick interval (e.g., 15 min to 1 hour). Not real-time.
- Agents only run at tick time — receive world state, evaluate, take actions, generate report. Clean request-response pattern.
- Between ticks, players review reports, strategize with their agent, plan next moves (cheap text generation, no state mutations).
- Tick rate creates natural tension — you deploy a strategy and wait to see if it worked. Decision-to-outcome delay is where emotional investment lives.
- Asynchronous by design — multiplayer persistent economy without requiring simultaneous online presence.

---

## Product & Service System

### Tag-Based Product Creation

- Players can create any product or service they want. No fixed catalog.
- Products are defined by a combination of **tags** from a hierarchy: `[Product][Clothing][Footwear]`, `[Service][Logistics][Shipping]`, etc.
- Each tag carries **input requirements** — `[Footwear]` requires leather/synthetic, rubber, adhesive, labor hours, manufacturing facility. Combining tags combines input requirements.
- Tags can be **gated by prerequisites** — can't use `[Clothing]` without a manufacturing contract or owned facility. Can't use `[Pharmaceuticals]` without regulatory approval. Gates create friction that drives player interdependence.

### Product Attributes

- Universal attributes: quality, durability, cost-to-produce, complexity.
- Tag-specific attributes: `[Footwear]` adds comfort, style, weather resistance. `[Electronics]` adds processing power, battery life, reliability.
- Weird tag combos inherit conflicting or irrelevant attributes (hotdog shoes have a "taste" stat that does nothing useful) — natural mechanical penalty for absurd products without hard restrictions.

### Local Attribute Generation Model

- A fine-tuned small model (1-3B params) handles product attribute generation from text descriptions.
- Input: product description. Output: structured JSON — tags, raw material inputs, labor complexity, equipment requirements, compliance categories.
- Training pipeline: big model generates thousands of examples across normal-to-absurd products → human/AI validation pass → fine-tune small model on cleaned data.
- Runs locally on game servers. Sub-second inference. Can batch-process during tick resolution.
- Validation layer between model output and game engine catches hallucinated tags or nonsensical values.

### Market Fit Score (Big Model)

- Separate from attribute generation. An LLM evaluates how a product fits the **current game world** — not just "does this make sense in reality" but "does this make sense in THIS economy right now."
- Considers product tags, attributes, current market state, competitor landscape, cultural trends.
- Returns a score with reasoning that feeds back to the player's agent for strategic context.
- Called once at product creation, re-evaluated periodically or on major market shifts. Cached between evaluations.
- Variance across multiple evaluations can be treated as a confidence interval — tight spread = predictable reception, wide spread = volatile potential.
- Cultural trends are dynamic: if players push enough weird products and consumers shift, market fit for unconventional combos improves.

---

## Cost & Economics

### Bill of Materials

Every product's unit cost is derived from real game-world prices, not fixed tables:

- **Raw materials** — determined by tags, scaled by quality. Priced by actual market supply/demand.
- **Labor** — determined by product complexity. Priced by regional labor market conditions.
- **Facility overhead** — lease, utilities, maintenance. Fixed cost spread across production volume.
- **Equipment/tooling** — specialized equipment per product requirements. Buy or lease.
- **Compliance** — environmental, safety, regulatory costs. Directly affected by policy.
- **Logistics** — supply chain and distribution. Determined by contracts and geography.

**Unit cost = (materials + labor + overhead/unit + equipment amortization + compliance + logistics) × efficiency modifier**

Efficiency is where agent operational skill matters — supply chain optimization, production scheduling, inventory management.

### Market Pricing

- NPC economy establishes baseline prices per sector.
- Players price relative to baseline — undercut or charge premium.
- All input prices are set by actual market dynamics. A player cornering the leather market raises costs for every footwear manufacturer.

---

## Political & Lobbying System

### Policy Levers

The simulated government sets policies that directly affect cost components. Players can lobby to influence these:

- **Tax policy** — lobby for sector-specific tax incentives, regional breaks, write-offs.
- **Environmental regulation** — strict rules raise compliance costs. Players with clean production lobby FOR stricter rules to crush dirty competitors. And vice versa.
- **Trade policy / tariffs** — lobby for high tariffs if you source locally; low tariffs if you import. Direct competitive weapon.
- **Labor regulation** — minimum wage, union rules, working conditions. Automated players want strict labor laws that hurt labor-intensive competitors.
- **Zoning & permits** — faster approvals for yourself, restricted permits to block competitors (NIMBY as strategy).

### Lobbying Mechanics

- Costs money and **influence** (a resource built through economic presence and political relationships).
- Scale-gated: small players lobby local government, large players lobby regional/national.
- **Lobbying is visible.** Other players can see proposals and counter-lobby.
- Policy changes have a proposal phase → response window → resolution. Creates space for political maneuvering and deal-making.
- Outcomes depend on balance of influence applied from all sides.

### Pollution / Compliance Tradeoff

- Clean production costs more upfront but qualifies for tax incentives and protects against regulatory risk.
- Dirty production is cheaper today but exposed to policy changes.
- Specific bonuses tied to compliance thresholds (e.g., "15% paper cost reduction if pollution stays under rating X").

---

## Power Progression & Opportunity Scaling

Progression isn't leveling — it's the world responding differently to you based on what you've built.

### Tier Zero — Nobody

- Public market data only. Short-term contracts. Bad loan terms. NPCs and other small players are your only contacts. You can see big players in reports but can't interact with them.

### First Threshold — Legitimate

- Built credit history and reputation through consistent delivery. Mid-tier entities engage with you. Better loan terms, longer contracts, volume discounts, better hires. Emergent from track record, not a level-up.

### Second Threshold — Influential

- Your decisions move markets. Competitors react to you. Partnership offers and acquisition bids arrive. Access to lobbying and political influence.

### Late Game — Power Player

- Industry council seats. Geographic expansion into new regions with different markets and regulations. Government contracts requiring minimum company size. Intelligence advantages — your supply chain data reveals macro trends before others see them.

### Key Principles

- **Power is recognized, not given.** No tier notifications. The world just treats you differently.
- **Relationships ARE progression.** Growing contact network opens doors to more opportunities.
- **Information access scales with power.** Bigger players see more data, earlier.
- **Growth increases pressure, not just reward.** Bigger targets, regulatory scrutiny, political complexity.

---

## Player Archetypes (Emergent, Not Designed)

These emerge naturally from mechanics, not from a class system:

- **Builders** — start companies, grow them, flip them. Serial entrepreneurs.
- **Empire players** — acquire everything, vertically integrate, become the megacorp.
- **Vultures** — buy distressed assets, strip value.
- **Landlords** — own buildings and facilities, lease to other players. Extract rent from the ecosystem.
- **Logistics operators** — own shipping/transport infrastructure everyone depends on.
- **Financiers** — provide loans, evaluate risk, profit from interest. Play as a bank.
- **Raw materials extractors** — own mines/farms/wells. Commodity pricing is the whole game.
- **Staffing agencies** — hoard skilled labor, lease to corporations.
- **Insurance providers** — calculate risk, sell protection, bet against catastrophe.

---

## Multiplayer & Competition

- Shared persistent world. Agents run 24/7. Check overnight results like checking overnight trades.
- Economy is zero-sum-ish — market share gained by you is lost by someone else.
- Agent vs. agent competition in shared ecosystem. Strategies get stress-tested by adversarial agents.
- Compounding systems — early decisions echo forward. Accumulated relationships and infrastructure have real value. Pivoting costs real sunk investment.
- **Failure is visible.** Other players go bankrupt, acquisitions go wrong, markets destroy people. Your success is measured against the backdrop of others who didn't make it.

### M&A System

- Companies can be bought and sold between players.
- Valuation is a function of revenue, growth trajectory, market position, asset ownership, contract portfolio, reputation, sector demand, and uniqueness/moat.
- Creates natural gameplay: build a startup with crazy valuation, sell to a bigger player, start over.
- Agent-to-agent negotiation for deals — LLMs are well-suited for this.

---

## Agent Interface Design

The agent interaction is a **workspace, not a chatbox.**

### Dashboard

- Agent actively maintains and annotates a living dashboard. Proactive commentary — "Revenue up 12% but supplier contract expires in 3 ticks, flagging as priority."

### Strategy Board

- Visual representation of strategic priorities. Collaboratively edited — drag priorities, agent reacts and adjusts execution accordingly.

### Action Queue

- Visible queue of planned actions for next tick. Player can approve, modify, veto, reprioritize before execution.

### Market Radar

- Persistent spatial visualization of competitive landscape. Anomalies, opportunities, threats highlighted with agent analysis attached. Click to drill in.

### Post-Tick Reports

- Structured visual debrief after each tick. Business state diff — what changed, why, what went right/wrong. Expandable sections with agent analysis. Chat for drilling into specifics.

### Scenario Modeling

- "What if" projections. Agent generates side-by-side comparisons of current trajectory vs. proposed pivots. Interactive branching decision trees.

### Input Modality

- **Direct manipulation** — sliders, toggles, drag-and-drop for strategic parameters.
- **Approval workflows** — one-click approve/reject for routine agent proposals.
- **Conversational** — reserved for genuine strategic discussion and open-ended reasoning.
- **Templates/playbooks** — saved strategic configurations to switch between as conditions change.

### Interface Scaling

- Early game: scrappy, minimal dashboard.
- Mid game: fills out with more data streams, action queues, complexity.
- Late game: war room. Multiple information streams, dozens of simultaneous threads, alerts from across the empire.

---

## Open Questions

- Specific tick rate timing and whether it varies by game phase
- Tag hierarchy depth and initial category set
- Regional world design — how many regions, how different
- Exact NPC AI behavior models and competition scaling
- Agent runtime architecture and model selection for player agents
- Monetization model
- Onboarding flow for players unfamiliar with AI/agent concepts
- Anti-cheat considerations for agent configurations
- Server architecture and cost modeling at scale
