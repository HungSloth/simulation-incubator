# Simulation Layer Architecture

## Core Principle

The simulation layer has zero LLM calls. It is a pure, deterministic state machine:

```
world_state(t) + queued_actions → world_state(t+1)
```

Fast, no I/O during resolution. NPC companies run on rule-based logic — rational but predictable. Full tick resolution should take seconds regardless of player count.

## Decoupled from Agent Layer

- **Sim layer** — processes transactions, manufacturing, services, NPC behavior, market pricing. Pure data.
- **Agent layer** — LLM calls happen between ticks, producing queued actions for the next sim run.

Agents never run inside tick resolution. Tick resolution never waits on an LLM.

## Batch Processing + Playback

The simulation resolves authoritative epochs in batches and records them as a time-series of events, checkpoints, and presentation frames. A presentation layer plays this back at a controlled rate, creating the appearance of a continuously moving live market without exposing the internal cutoff logic to players.

```
Sim epoch resolves → events/checkpoints/frames recorded
  ↓
Presentation layer streams market data at controlled playback rate
  ↓
Players see live-looking price charts, company activity, market movement
```

Benefits:
- Computational spikes don't affect player experience — always serving from buffer
- Sim can stay slightly ahead of presentation — enough headroom for issues without making player input feel fake
- Full replay and audit come from the event log and checkpoints
- Balance testing: run sim at 100x speed, observe emergent behavior, adjust

## Time Model

The simulation has two layers of time:

- **Epoch** — the player-facing business cycle. Contracts advance, inventories update, orders settle, and reports are generated at this cadence.
- **Substeps** — internal deterministic phases inside one epoch. These are not exposed to the player.

The player never sees a global "decision window" or "lockout period." They can edit plans continuously. Internally, every submitted change is assigned to the earliest still-open epoch:

- If the current epoch has not sealed yet, the change is scheduled for that epoch.
- If the seal already passed, the change is queued for the next epoch.
- The UI can surface this as `scheduled for current cycle` or `scheduled for next cycle`.

This keeps the simulation deterministic while preserving the feeling of a live, always-editable business.

## Resolution Cycle

```
Epoch N sealed
  ↓
Resolve deterministic substeps for epoch N
  ↓
Write event log, checkpoint, and playback frames
  ↓
Presentation layer streams epoch N to players
  ↓
Players and agents continuously submit changes against the earliest open future epoch
```

## Always-On

The world advances continuously whether players are present or not. If a player hasn't submitted new actions, the sim uses their last confirmed standing orders and risk limits, which are typically derived from the mission statement maintained in the agent layer.

## What the Simulation Tracks

The sim should only track entities explicitly when individual identity matters to gameplay.

Detailed storage and projection structure live in `Ideas/data-model.md`.
Attribute propagation and buyer-specific evaluation live in `Ideas/attribute-influence-model.md`.

### Explicit Entities

These are simulated as named actors with state, history, and relationships:

- Companies
- Facilities
- Warehouses and inventory positions
- Products, materials, parts, and services
- Contracts, loans, insurance policies, and lobbying proposals
- Logistics lanes, vehicles, and route capacity
- Governments and policy objects

If the player might care about a specific supplier, lender, retailer, warehouse, or competitor, it should exist explicitly.

### Aggregated Population

Ordinary people should not be simulated one-by-one. The world may represent millions of residents, but the sim tracks them in aggregate:

- **Consumer cohorts** — households grouped by region, income band, and preference profile
- **Labor pools** — available workers grouped by region, skill tier, and certification
- **Institutional demand pools** — steady demand from hospitals, schools, government, and other non-player organizations

This preserves scale without the cost or noise of simulating individual citizens.

## Population and Demand Model

A consumer cohort is a demand bucket, not a person. Example:

```json
{
  "id": "north_mid_urban_families",
  "region": "North",
  "households": 420000,
  "category_budgets": {
    "Footwear": 18.0
  },
  "preferences": {
    "price_sensitivity": 0.55,
    "durability": 0.80,
    "style": 0.35,
    "eco_preference": 0.20,
    "trend_sensitivity": 0.30
  }
}
```

The cohort does not choose between every product in the world. It only evaluates products that are:

- In a category it buys
- Available in its region
- Stocked by reachable retail or distribution channels
- Within plausible price range

Demand is computed by scoring each eligible product against the cohort's weighted preferences, then allocating market share deterministically across the available options.

## Labor Model

Labor works the same way as consumer demand: aggregated first, explicit only when strategically important.

- Common workers live in regional labor pools
- Wage pressure rises when local demand exceeds available hours
- Certifications and specialization gate certain industries
- Rare executive or specialist roles can become explicit named people later if that adds gameplay value

This gives the world labor shortages, wage competition, and regional specialization without needing an HR sim for every NPC company.

## Baseline Market Stability

The zero-player world needs stabilizers so the economy works before any real player arrives.

- **Anchor NPC firms** keep essential sectors alive
- **Longer-duration contracts** reduce total market churn each epoch
- **Background import/export pools** cap extreme shortages and absorb oversupply
- **Institutional demand** creates steady baseline consumption even when consumer trends swing
- **NPC backfill rules** slowly repopulate sectors that collapse or are abandoned

The goal is not a perfectly closed economy on day one. The goal is a believable, legible economy that remains stable enough to play against.

## Worked Example: One Epoch of Demand Resolution

Below is a simplified example for how a footwear market could resolve in one region without simulating individual shoppers.

### Starting State

Region: `North`

Consumer cohort:

- `420,000` mid-income urban households
- Budget for footwear this epoch: `0.12` pairs per household
- Total category demand: `50,400` pairs

Available products in-region:

1. `NPC Budget Boots`
   - Price: `60`
   - Durability: `55`
   - Style: `30`
   - Availability cap: `28,000`

2. `Player Work Boots`
   - Price: `82`
   - Durability: `88`
   - Style: `45`
   - Availability cap: `18,000`

3. `Premium Fashion Boots`
   - Price: `120`
   - Durability: `70`
   - Style: `90`
   - Availability cap: `14,000`

Cohort preference weights:

- Price sensitivity: `0.55`
- Durability preference: `0.80`
- Style preference: `0.35`

### Step 1: Compute Product Utility

One possible deterministic scoring formula:

```text
utility =
  category_fit
  + durability * durability_weight
  + style * style_weight
  - price_index * price_sensitivity
```

Using a normalized `0-100` scale and a simple price index:

1. `NPC Budget Boots`
   - `100 + (55 * 0.80) + (30 * 0.35) - (60 * 0.55)`
   - `100 + 44 + 10.5 - 33`
   - `121.5`

2. `Player Work Boots`
   - `100 + (88 * 0.80) + (45 * 0.35) - (82 * 0.55)`
   - `100 + 70.4 + 15.75 - 45.1`
   - `141.05`

3. `Premium Fashion Boots`
   - `100 + (70 * 0.80) + (90 * 0.35) - (120 * 0.55)`
   - `100 + 56 + 31.5 - 66`
   - `121.5`

The player product scores highest for this cohort because its durability premium outweighs its higher price.

### Step 2: Convert Utility to Demand Share

For a simple deterministic approximation, convert scores into proportional share:

```text
total_utility = 121.5 + 141.05 + 121.5 = 384.05
```

Raw demand share:

- `NPC Budget Boots`: `121.5 / 384.05 = 31.6%`
- `Player Work Boots`: `141.05 / 384.05 = 36.7%`
- `Premium Fashion Boots`: `121.5 / 384.05 = 31.6%`

Raw unit demand from `50,400` pairs:

- `NPC Budget Boots`: `15,926`
- `Player Work Boots`: `18,497`
- `Premium Fashion Boots`: `15,926`

### Step 3: Apply Capacity and Inventory Limits

The player only has `18,000` pairs available, so it sells out and leaves `497` pairs of unmet demand.

Final first-pass sales:

- `NPC Budget Boots`: `15,926`
- `Player Work Boots`: `18,000`
- `Premium Fashion Boots`: `14,000` cap reached, leaving `1,926` unmet demand

Unmet demand after caps:

- `497 + 1,926 = 2,423` pairs

### Step 4: Reallocate Spillover

The remaining `2,423` pairs are reallocated to the best remaining available substitute.

If `NPC Budget Boots` still has inventory, it captures the spillover:

- `NPC Budget Boots`: `15,926 + 2,423 = 18,349`

Final sales for the epoch:

- `NPC Budget Boots`: `18,349`
- `Player Work Boots`: `18,000`
- `Premium Fashion Boots`: `14,000`

### Step 5: Feed the Rest of the Simulation

Those sales then drive downstream state updates:

- Retail inventory decreases
- Warehouses place replenishment orders
- Manufacturers consume leather, rubber, adhesive, and labor hours
- If leather inventory tightens, next-epoch material prices rise
- If the player repeatedly sells out, its agent can justify capacity expansion
- Competitors can react by cutting price, upgrading quality, or shifting segments

No individual household was simulated, but the world still produced recognizable market behavior: demand segmentation, stockouts, substitution, and price pressure.

## Rule of Thumb

Simulate explicitly only what the player can reason about individually.

- If the player might say "that supplier," "that lender," or "that factory," make it explicit.
- If the player would never inspect it one-by-one, aggregate it.

## Key Properties

- **Deterministic** — same inputs always produce same outputs
- **Event-sourced** — every action is an event, full audit trail
- **Region-parallelizable** — most economic interactions are local
- **Independently testable** — sim can run without any agent or player layer attached
