# Simulation Incubator Starter

## What This Package Is

This folder is a self-contained starter kit for building the first pass of the AssistedEmpire simulation layer in a fresh repository.

The immediate goal is not to build the whole game.

The immediate goal is to build a deterministic baseline economy simulation that can run a few hundred ticks without obvious collapse.

## Read These First

Read in this order:

1. `docs/simulation-layer.md`
2. `docs/data-model.md`
3. `docs/attribute-influence-model.md`
4. `docs/agent-economy-game-design.md`

Reference schemas:

- `reference/product_schema.py`
- `reference/service_schema.py`

## Mission

Build a first-pass simulation core that:

- runs as a deterministic epoch-based state machine
- models a small NPC-only economy
- uses aggregated consumer demand and labor pools
- uses explicit companies, facilities, inventories, and offers
- includes stabilizers so markets do not permanently collapse
- produces metrics and snapshots that let us inspect stability

The simulation layer must have zero LLM calls.

## Target Outcome

At the end, there should be a runnable prototype that can:

- seed a small world
- resolve `200-500` epochs
- emit tick-by-tick metrics
- serialize snapshots and event logs
- demonstrate stable baseline behavior under a fixed seed

This is a simulation incubator, not a production server.

## Strong Recommendation: Use Python

Use Python 3.12+ unless there is a strong reason not to.

Suggested implementation style:

- dataclasses or Pydantic models for core entities
- JSON or YAML seed data
- in-memory simulation state for V1
- JSON/CSV outputs for metrics and snapshots

Do not spend early effort on Postgres integration. The design docs describe the long-term data model, but this prototype should prove simulation behavior first.

## Scope for V1

### Must Have

- deterministic epoch loop
- seeded RNG
- explicit NPC companies
- explicit facilities and inventories
- consumer cohorts
- labor pools
- buy/sell offers or a simple market-clearing mechanism
- production and replenishment
- background import/export stabilizers
- solvency tracking
- metrics output per epoch
- tests for determinism and core invariants

### Nice to Have

- multiple regions
- simple logistics friction between regions
- a small attribute-based demand model
- basic charts or CSV rollups
- checkpoint/save-load support

### Out of Scope

- player agents
- chat or UI
- lobbying and politics
- M&A
- contract negotiation language
- product generation pipelines
- full dynamic taxonomy growth
- production-grade database or API stack

## Recommended Minimal World

Do not start with a giant economy.

Start with something like:

- `2-3` regions
- `20-50` NPC companies
- `3-5` labor pools per region
- `4-8` consumer cohorts total
- `2` supply chains

Suggested supply chains:

1. staple goods
   - `grain -> flour -> bread`

2. manufactured goods
   - `leather + rubber + steel -> work_boots`

This gives:

- one high-volume essential demand lane
- one manufactured product lane with richer attributes
- enough supply chain structure to reveal instability

## Suggested Entity Set

Minimum useful entities:

- `Region`
- `ItemDefinition`
- `Company`
- `Facility`
- `InventoryBalance`
- `SellOffer`
- `ConsumerCohort`
- `LaborPool`
- `BackgroundMarket`
- `SimEpoch`
- `SimEvent`

Optional but useful:

- `ProductionRecipe`
- `PriceSeries`
- `Checkpoint`

## Suggested Epoch Phases

Keep the order deterministic and explicit.

Suggested first-pass phase order:

1. apply external stabilizers and scheduled changes
2. refresh labor availability and wage pressure
3. let NPCs choose production targets and pricing updates
4. resolve production capacity and consume inputs
5. move produced goods into inventory
6. clear consumer demand by region and item
7. clear institutional/background demand
8. settle cash, costs, wages, and insolvency
9. update price indices and trend metrics
10. emit events, snapshot, and metrics

If needed, split into substeps, but keep the total pipeline auditable.

## NPC Behavior Expectations

NPCs do not need to be smart.

They do need to be:

- deterministic
- rational enough to keep operating
- predictable enough for players to eventually beat

Good V1 behavior:

- restock if profitable
- lower price when inventory piles up
- raise price when inventory is tight
- reduce production when repeatedly unprofitable
- buy from background imports if shortages are severe
- re-enter sectors slowly if critical supply disappears

Avoid complicated strategic AI in the first pass.

## Stability Mechanisms You Should Include From Day One

These are not optional if the goal is "run hundreds of ticks without collapse."

- background import floors for critical shortages
- background export sinks for runaway oversupply
- baseline consumer demand for staples
- longer-lived inventories instead of instant full clearing every tick
- anchor NPC firms in essential sectors
- simple sector backfill rules if supply vanishes

Without these, the first prototype will probably oscillate or die.

## Attributes for V1

Do not implement the full attribute system in the first pass.

Use a very small vocabulary, such as:

- `quality`
- `durability`
- `style`
- `safety_rating`
- `reliability`

Apply them only where they clearly matter:

- bread: mostly price, reliability, availability
- work boots retail: price, durability, style
- work boots institutional/PPE: price, durability, safety_rating, reliability

The full future model is described in `docs/attribute-influence-model.md`.

## Required Outputs

The prototype should produce:

- a machine-readable event log
- per-epoch summary metrics
- final world snapshot
- simple stability report

Recommended per-epoch metrics:

- price per key item and region
- units produced / sold
- inventory levels
- shortage rate
- firm cash and solvency counts
- labor utilization
- import/export stabilizer usage

## Required Tests

At minimum, implement tests for:

1. determinism
   - same seed + same config = same output

2. non-negative invariants
   - no negative inventory
   - no negative labor hours
   - no negative units sold

3. stability smoke test
   - run `200-500` epochs without fatal crash
   - essential goods remain available most of the time
   - most NPC firms remain solvent

4. conservation sanity
   - consumed inputs and produced outputs reconcile with recipes and inventory updates

## Definition of Done

This first pass is successful if:

- the simulation runs from a fixed seed without manual intervention
- the same seed is reproducible
- prices move but do not instantly explode or flatline
- staple supply remains viable
- at least one manufactured chain stays active
- the output is inspectable enough to debug why the economy moved the way it did

It is acceptable if the first version is rough, simplistic, or ugly internally.

It is not acceptable if:

- the market collapses permanently by default
- the simulation is opaque
- hidden randomness breaks reproducibility
- the design is overbuilt before stability is proven

## Suggested Repo Layout

This is only a recommendation:

```text
src/
  sim/
    models.py
    seed.py
    engine.py
    phases/
    npc_policy.py
    metrics.py
    io.py
tests/
data/
  seeds/
  outputs/
```

## Practical Guidance

When in doubt:

- favor stability over realism
- favor inspectability over elegance
- favor simple explicit rules over premature abstractions
- favor narrow scope over feature completeness

The first job is to prove that a small baseline economy can survive.

Once that works, complexity can be layered in safely.
