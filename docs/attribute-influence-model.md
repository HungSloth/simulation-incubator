# Attribute Influence Model

## Purpose

This document defines how item and service attributes influence the simulation without collapsing into either:

- meaningless flavor stats
- or universal "best build" stat stacks

The target design rule is:

```text
Not every attribute matters everywhere.
Every meaningful attribute matters somewhere.
```

Players should feel like attributes are real levers they can reason about, optimize around, and specialize into.

## Core Principles

### 1. Contextual, Not Universal

The same attribute should mean different things in different contexts.

Example:

- `durability` matters to consumer repeat purchase, returns, and worker equipment replacement
- `style` matters heavily to retail demand and branding
- `style` should matter little or not at all when a factory buys steel-toe boots for worker safety

### 2. Same Item, Different Buyers

Different cohorts and organizations should score the same product differently.

Examples:

- a budget household
- a premium retail buyer
- a construction firm buying PPE
- a government procurement office

This prevents the market from collapsing into one objectively correct answer.

### 3. Thresholds and Diminishing Returns

Attributes should rarely scale linearly forever.

Good patterns:

- safety rating below `60` disqualifies some buyers
- durability from `40 -> 70` matters more than `85 -> 95`
- style may have strong impact in fashion segments but limited payoff elsewhere

This prevents endless stat stacking from dominating.

### 4. Tradeoffs Must Be Real

Attributes should usually have cost, supply, speed, or compliance implications attached.

Examples:

- higher durability may require more expensive materials
- better safety may increase complexity and production time
- low-cost goods may sacrifice defect rate or lifespan
- higher precision parts may raise quality ceiling but reduce yield if the producer is sloppy

### 5. Explainable to the Player

The simulation should not feel magical.

A player should be able to inspect a product, supplier, or report and understand:

- which attributes mattered
- where they mattered
- what they changed downstream

## Attribute Layers

Attributes should exist at three distinct layers.

### 1. Canonical Item Attributes

Stored on `item_definition`.

These represent the baseline expected characteristics of the item concept.

Examples:

- `durability_base`
- `quality_ceiling`
- `complexity`
- tag-specific attributes like `comfort`, `style`, `weather_resistance`

### 2. Producer-Realized Attributes

Stored on a producer-specific product line, offer, or batch.

These represent how well a specific company realizes the item.

Examples:

- realized durability
- realized defect rate
- actual safety certification coverage
- finish consistency
- brand trust

This is what makes supplier choice matter.

### 3. Effective Operating Attributes

Computed during simulation from the item, the producer, and the current operating environment.

Examples:

- effective durability after poor storage or transport damage
- effective reliability after rushed production
- effective compliance risk under current regulation
- effective lead time under congested logistics

This keeps the world dynamic without needing to mutate the canonical item definition itself.

## Attribute Classes

Not all attributes belong to the same gameplay lane.

### Demand-Facing Attributes

These influence consumer or buyer preference.

Examples:

- `style`
- `comfort`
- `taste`
- `prestige`
- `eco_signal`
- `brand_trust`

### Operational-Use Attributes

These influence how the buyer's own business runs after purchase.

Examples:

- `durability`
- `safety_rating`
- `reliability`
- `maintenance_interval`
- `worker_usability`

### Production-Input Attributes

These influence downstream manufacturing outcomes.

Examples:

- `purity`
- `precision`
- `consistency`
- `yield_factor`
- `compatibility`

### Risk and Compliance Attributes

These influence regulation, insurance, and downside risk.

Examples:

- `defect_rate`
- `certification_coverage`
- `traceability`
- `pollution_intensity`
- `hazard_level`

### Service Attributes

Services should use the same framework with service-appropriate fields.

Examples:

- `response_time`
- `uptime`
- `regulatory_burden`
- `risk_assessment`
- `customer_experience`

## Influence Lanes

Every simulation system should declare which attributes it reads.

Recommended first-pass lanes:

1. `consumer_demand`
2. `institutional_procurement`
3. `worker_equipment_effect`
4. `production_input_effect`
5. `returns_and_warranty`
6. `compliance_and_policy`
7. `maintenance_and_downtime`
8. `brand_and_reputation`

An attribute does not need to affect all eight lanes. It just needs to affect the right ones.

## Attribute Influence Matrix

This is the core idea: each lane reads a subset of attributes with its own weights and rules.

| Lane | Strong Attributes | Common Outputs |
| --- | --- | --- |
| `consumer_demand` | `price`, `style`, `comfort`, `durability`, `brand_trust`, `eco_signal` | market share, premium tolerance, repeat purchase |
| `institutional_procurement` | `price`, `reliability`, `safety_rating`, `certification_coverage`, `lead_time` | contract win rate, renewal rate |
| `worker_equipment_effect` | `durability`, `safety_rating`, `worker_usability` | injury risk, replacement cycle, productivity |
| `production_input_effect` | `purity`, `precision`, `consistency`, `compatibility`, `yield_factor` | scrap rate, quality ceiling, throughput |
| `returns_and_warranty` | `durability`, `defect_rate`, `consistency` | return rate, support cost, reputation drag |
| `compliance_and_policy` | `certification_coverage`, `traceability`, `pollution_intensity`, `hazard_level` | fines, eligibility, insurance cost |
| `maintenance_and_downtime` | `reliability`, `maintenance_interval`, `defect_rate` | downtime, repair spend, asset utilization |
| `brand_and_reputation` | `style`, `quality`, `consistency`, `return_rate` | brand growth, premium capture, future demand |

This matrix should be data-driven, not hard-coded into scattered system-specific logic.

## Buyer Context Profiles

Buyers should not all share the same preferences.

Each buyer type or cohort should have a profile that modifies lane weights.

Examples:

- `budget_household`
- `premium_household`
- `industrial_procurement`
- `government_procurement`
- `luxury_retailer`

Example:

```json
{
  "profile_id": "industrial_procurement",
  "lane_weights": {
    "institutional_procurement": 1.0,
    "worker_equipment_effect": 0.9,
    "brand_and_reputation": 0.1
  },
  "attribute_weights": {
    "price": 0.55,
    "durability": 0.85,
    "safety_rating": 1.00,
    "style": 0.05,
    "lead_time": 0.60
  },
  "minimum_thresholds": {
    "safety_rating": 65,
    "certification_coverage": 70
  }
}
```

This means the same boots can win with construction firms and lose with fashion buyers.

## Influence Formula Pattern

Every lane can use a variation of the same general formula:

```text
effective_score =
  sum(attribute_value * lane_weight * buyer_weight * regional_modifier)
  + event_modifiers
  - cost_penalties
  - risk_penalties
```

Then apply:

- threshold gates
- diminishing returns
- substitution logic
- tie-breaking rules

The exact formulas can vary by lane, but the framework should stay consistent.

## Thresholds, Curves, and Breakpoints

These are what stop the simulation from becoming a solved stat spreadsheet.

### Hard Thresholds

Use when a requirement is binary or close to binary.

Examples:

- safety gear under required certification cannot be sold into regulated procurement
- food below hygiene threshold cannot enter institutional channels

### Soft Thresholds

Use when a stat becomes much more valuable after clearing a floor.

Examples:

- comfort below `40` heavily hurts footwear demand
- durability above `70` strongly reduces return rate, but gains beyond `85` taper off

### Diminishing Returns

Use when stacking a stat should still help, but not dominate.

Examples:

- `durability 50 -> 70` is a major upgrade
- `durability 88 -> 92` is noticeable but small

### Interaction Effects

Some attributes should multiply or unlock each other.

Examples:

- high `quality` plus high `brand_trust` produces stronger premium pricing than either alone
- high `precision` only improves output if the downstream factory has enough skill to exploit it
- high `style` matters more during a fashion trend event

## Supplier Choice Example: Work Boots

This is the concrete case the player should feel.

Three suppliers offer the same canonical item: `Steel-Toe Work Boots`.

### Supplier A: BudgetBoot Co.

- price: `58`
- durability: `52`
- safety_rating: `66`
- defect_rate: `8`
- lead_time: `1`

### Supplier B: IronStride

- price: `82`
- durability: `88`
- safety_rating: `79`
- defect_rate: `2`
- lead_time: `2`

### Supplier C: FlashGear

- price: `74`
- durability: `68`
- safety_rating: `72`
- defect_rate: `5`
- lead_time: `1`

### If the Buyer Is a Retailer

The relevant lanes are mostly:

- `consumer_demand`
- `returns_and_warranty`
- `brand_and_reputation`

Likely outcome:

- IronStride supports premium positioning and fewer returns
- BudgetBoot wins on low-cost segments
- FlashGear may be the best middle-market volume play

### If the Buyer Is a Construction Firm

The relevant lanes are mostly:

- `institutional_procurement`
- `worker_equipment_effect`
- `maintenance_and_downtime`

Likely outcome:

- IronStride may reduce injury risk and replacement frequency enough to justify the higher price
- BudgetBoot may look cheap up front but increase replacement spend and downtime
- FlashGear may win if cash is tight and safety requirements are moderate

### Downstream Business Impact

If the construction firm buys `1,000` pairs:

- BudgetBoot may require replacement every `3` epochs
- IronStride may require replacement every `5` epochs
- lower safety can increase incident probability
- higher defect rate can increase procurement friction and internal complaints

So the player is not buying an abstract stat block. They are choosing a real operating profile.

## Downstream Propagation Rules

Attributes should propagate only through relevant lanes.

### Retail Goods

Common propagation:

- `style` -> demand share, premium pricing
- `durability` -> return rate, brand trust, repeat demand
- `comfort` -> satisfaction, repeat demand
- `defect_rate` -> returns, reputation drag

### Worker Equipment / PPE

Common propagation:

- `durability` -> replacement cycle
- `safety_rating` -> injury risk, compliance eligibility
- `worker_usability` -> productivity, morale modifiers

### Manufacturing Inputs

Common propagation:

- `purity` -> output quality ceiling
- `precision` -> scrap rate
- `consistency` -> throughput stability
- `compatibility` -> process efficiency

### Services

Common propagation:

- `response_time` -> disruption risk
- `uptime` -> production continuity
- `customer_experience` -> renewal and reputation

## Preventing Dominant Builds

This is the main anti-ARPG-solved-build requirement.

### Use Multi-Lane Payoffs

A stat should help in one place and do little elsewhere.

Example:

- `style` is huge in fashion, weak in industrial procurement

### Use Environmental Variation

Regions, regulations, and world events should change which attributes are valuable.

Examples:

- strict safety regulation raises the value of `safety_rating`
- an eco trend raises the value of `eco_signal`
- supply shortages raise the value of `compatibility` and `yield_factor`

### Use Cost and Complexity Pressure

Higher-performing products should usually be harder or more expensive to sustain.

### Use Information Friction

Players should not always know the exact optimum in advance.

They learn from:

- sales outcomes
- return rates
- contract wins and losses
- incident reports
- agent analysis

### Use Segmented Demand

One great product should not satisfy every cohort equally well.

The world should support:

- premium specialists
- cheap volume sellers
- compliance-heavy industrial suppliers
- trend-driven brands

## UI / Explainability Requirements

If attributes matter, the client needs to show why.

Useful drill-downs:

- `Why did this product lose share?`
- `Why is this supplier more expensive?`
- `Why did operating costs fall after switching inputs?`
- `Which attributes drove this contract win?`

Useful explanations:

- `Higher durability reduced return rate by 2.8% over 7 epochs`
- `Safety rating above the regional threshold unlocked government procurement`
- `Lower consistency increased scrap by 6% in your assembly line`

If the player cannot inspect these relationships, the depth will exist mathematically but feel fake.

## Data Model Hooks

This system maps cleanly onto the existing data model.

Suggested additions:

- `attribute_definition`
- `attribute_lane_rule`
- `buyer_profile`
- `item_realized_attribute`
- `offer_effective_attribute`
- `attribute_effect_event`

### `attribute_definition`

Defines the canonical attribute vocabulary.

Key fields:

- `attribute_id`
- `name`
- `domain`
- `unit_kind`
- `default_min`
- `default_max`

### `attribute_lane_rule`

Defines how an attribute participates in a lane.

Key fields:

- `lane_id`
- `attribute_id`
- `weight`
- `curve_type`
- `threshold_min`
- `threshold_soft`
- `diminishing_after`
- `effect_target`

### `buyer_profile`

Defines how a cohort or organization values attributes.

Key fields:

- `profile_id`
- `profile_kind`
- `attribute_weights_json`
- `lane_weights_json`
- `thresholds_json`

### `item_realized_attribute`

Stores producer-specific realized values for an item.

Key fields:

- `item_id`
- `company_id`
- `attribute_id`
- `realized_value`
- `effective_from_epoch`
- `effective_to_epoch`

### `attribute_effect_event`

Stores explainable downstream impacts for reports and tooltips.

Key fields:

- `event_id`
- `source_entity_type`
- `source_entity_id`
- `lane_id`
- `attribute_id`
- `effect_value`
- `effect_target`
- `epoch_id`

## Implementation Guidance

V1 does not need a perfect universal system.

A pragmatic first pass is:

1. define `10-20` high-value attributes
2. define `5-8` influence lanes
3. define `6-10` buyer profiles
4. wire up explicit explanation events for the most visible downstream effects
5. expand only where the simulation is proving too flat

That gives you meaningful depth early without exploding design or engineering cost.

## Rule of Thumb

Attributes should be:

- broad enough to reuse across systems
- narrow enough to be interpretable
- contextual enough to prevent solved builds
- visible enough that players can learn from outcomes

If players can say, "this supplier costs more, but the higher durability and lower defect rate are worth it for my construction contracts," then the system is doing its job.
