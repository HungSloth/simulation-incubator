# Simulation Data Model

## Purpose

This document describes how the simulation should store authoritative data, historical events, and client-facing read models.

How attributes propagate through buyers, suppliers, and downstream systems is defined separately in `Ideas/attribute-influence-model.md`.

The key rule is:

```text
Canonical write model for correctness
+ projection/read model for speed and UI clarity
```

Do not make the client assemble raw simulation state from dozens of normalized tables. The client should mostly read from pre-shaped projections built for drill-downs, charts, and dashboards.

## Storage Philosophy

Start with one primary relational database, not a pile of specialized infrastructure on day one.

Recommended baseline:

- **Postgres** as the source of truth
- **Append-only event log** for audit and replay
- **Current-state relational tables** for live simulation state
- **Projection tables** for client pages, dashboards, and agent observation packets
- **Compressed checkpoints** every N epochs for fast recovery and replay

Optional later:

- Object storage for archived checkpoints and batch exports
- Separate search service only if Postgres search becomes a bottleneck
- Separate analytics warehouse only if historical queries become too heavy

## The Four Storage Layers

### 1. Definitions

Mostly stable reference data and reusable definitions:

- `region`
- `tag`
- `tag_closure`
- `item_definition`
- `item_tag`
- `recipe_component`
- `facility_type`
- `equipment_type`
- `compliance_rule`
- `cohort_template`

This is the world vocabulary.

### 2. Operational State

Authoritative current world state used by the sim:

- `company`
- `facility`
- `inventory_balance`
- `inventory_reservation`
- `contract`
- `loan`
- `insurance_policy`
- `policy_proposal`
- `logistics_lane`
- `sell_offer`
- `buy_request`
- `consumer_cohort_state`
- `labor_pool_state`
- `background_market_state`
- `player_submission`

This is the data the epoch resolver reads and mutates.

### 3. History and Replay

Append-only records of what happened and why:

- `sim_epoch`
- `sim_event`
- `submission_event`
- `external_world_event`
- `checkpoint_manifest`

This is the audit trail and replay substrate.

### 4. Projections / Read Models

Denormalized tables shaped for queries and UI:

- `product_index_row`
- `product_detail_projection`
- `product_region_projection`
- `product_producer_projection`
- `company_index_row`
- `company_detail_projection`
- `market_region_snapshot`
- `price_candle_hourly`
- `agent_observation_projection`
- `player_dashboard_projection`

These should be cheap to query and stable for the frontend.

## Core Rule: Do Not Store the Whole World as One Blob

Checkpoints can be blobs.

The live world should not be.

If the current world state only exists as a giant serialized object, all of these become painful:

- product search
- company drill-downs
- market charts
- agent context packets
- debugging specific contracts or inventories

The canonical live state should stay relational and queryable. Checkpoints are an optimization for restore and replay, not the primary way the game reads state.

## Identity Model

Stable IDs matter because the UI, event log, and agent memory all need to refer to the same object over time.

Use stable IDs for:

- companies
- facilities
- items
- contracts
- policies
- regions
- cohorts
- offers and orders

Good default:

- `uuidv7` or another time-sortable unique ID

## Item Model

The economy needs a stronger structure than "everything is just a product row."

Use three layers:

### 1. Taxonomy Node

Conceptual category in the game ontology.

Examples:

- `Product > Clothing > Footwear > Workwear`
- `Material > Metal > Steel`
- `Service > Logistics > Shipping`

This powers navigation and faceted filtering.

### 2. Item Definition

The canonical item identity.

Examples:

- `steel-toe work boots`
- `recycled notebook paper`
- `regional refrigerated trucking service`

This stores:

- canonical name
- slug
- item kind
- generated attributes
- compliance requirements
- tag path
- recipe summary
- searchable aliases

This is the page players think of as "the product."

### 3. Market Offering

A specific company selling or buying that item in a specific place at a specific time.

Examples:

- North region, `Slate River Manufacturing`, `steel-toe work boots`, ask price `82`
- South region, `Iron Mile Footwear`, `steel-toe work boots`, ask price `76`

This stores:

- company
- facility or market node
- price
- quantity
- quality band
- lead time
- contract terms

This is the page players think of as "the current offer."

## Why This Matters for the Client

An intuitive product index should not dump every offer into one flat list.

The natural click path is:

```text
Category
→ item definition
→ regional market view
→ specific producer or offer
```

That gives the player progressively deeper detail:

1. "Show me all work boots"
2. "Show me this work boot product"
3. "Show me where it sells and who makes it"
4. "Show me this producer's exact listing and contract options"

## Suggested Canonical Tables

These are not final SQL definitions. They are the structural shape to aim for.

### `item_definition`

Core identity for any product, material, part, equipment, or service.

Key fields:

- `item_id`
- `kind`
- `canonical_name`
- `slug`
- `status`
- `primary_tag_id`
- `leaf_tag_id`
- `quality_ceiling`
- `durability_base`
- `complexity`
- `attributes_json`
- `compliance_json`
- `created_epoch`

Design rule:

- Frequently filtered/sorted fields should be typed columns
- Long-tail variable attributes should live in `attributes_json`

If durability, complexity, and price fit are common UI filters, they should not be buried in JSON.

### `item_tag`

Associates items with one or more tags.

Key fields:

- `item_id`
- `tag_id`
- `depth`

### `company`

Key fields:

- `company_id`
- `name`
- `kind`
- `region_id`
- `credit_score`
- `reputation`
- `cash_balance`
- `tier`
- `status`

### `facility`

Key fields:

- `facility_id`
- `company_id`
- `region_id`
- `facility_type_id`
- `capacity_units`
- `utilization`
- `labor_slots`
- `operating_cost`

### `inventory_balance`

Inventory should be queryable by owner, location, and item.

Key fields:

- `owner_type`
- `owner_id`
- `location_id`
- `item_id`
- `quantity_on_hand`
- `quantity_reserved`
- `average_cost`
- `updated_epoch`

### `consumer_cohort_state`

Key fields:

- `cohort_id`
- `region_id`
- `households`
- `income_band`
- `category_budget_json`
- `preference_weights_json`
- `trend_bias_json`

### `labor_pool_state`

Key fields:

- `labor_pool_id`
- `region_id`
- `skill_tier`
- `certifications_json`
- `available_hours`
- `wage_index`

### `sell_offer`

Key fields:

- `offer_id`
- `company_id`
- `facility_id`
- `region_id`
- `item_id`
- `price`
- `quantity_available`
- `quality_band`
- `lead_time_epochs`
- `valid_from_epoch`
- `valid_to_epoch`

## Event Storage

Every resolved epoch should produce structured events, not just "state changed."

Example event types:

- `production_completed`
- `inventory_transferred`
- `retail_sale_recorded`
- `offer_posted`
- `contract_signed`
- `loan_payment_made`
- `price_index_updated`
- `policy_effect_applied`

Suggested event shape:

```json
{
  "event_id": "01JX...",
  "epoch_id": 142,
  "event_type": "retail_sale_recorded",
  "region_id": "north",
  "entity_refs": {
    "buyer_cohort_id": "north_mid_urban_families",
    "seller_company_id": "cmp_slate_river",
    "item_id": "itm_steel_toe_boots"
  },
  "payload": {
    "units": 18000,
    "avg_price": 82
  }
}
```

The payload can be JSON, but the event envelope should still have typed columns for the most common filters:

- `epoch_id`
- `event_type`
- `region_id`
- `primary_entity_type`
- `primary_entity_id`

## Checkpoints

Checkpoints exist for restore speed and replay speed, not as the primary query model.

Recommended pattern:

- Append events for every epoch
- Update current-state tables transactionally
- Emit a compressed checkpoint every `10-50` epochs
- Archive old checkpoints to object storage later if needed

A checkpoint can be:

- compressed JSON
- binary snapshot
- or a database-native export bundle

But the current world should still be readable from relational tables without needing to load a checkpoint blob.

## Projection Strategy

The frontend and agent layer should mostly read projections, not raw transactional tables.

Projections are rebuilt or incrementally updated from canonical state after each resolved epoch.

### Why Projections Matter

They make these fast and simple:

- product catalog pages
- sortable market tables
- sparkline charts
- company overview panels
- agent observation packets
- "what changed?" debrief views

### Product Index Projection

The product index should be a purpose-built table, not a live join across item, tags, prices, companies, and volume history.

Suggested shape for `product_index_row`:

- `item_id`
- `canonical_name`
- `slug`
- `kind`
- `primary_category`
- `tag_path_text`
- `price_last`
- `price_change_7d`
- `units_sold_7d`
- `producer_count`
- `region_count`
- `quality_ceiling`
- `durability_base`
- `complexity`
- `availability_status`
- `trend_score`
- `top_attribute_summary`
- `search_text`

This is what powers:

- text search
- filter chips
- table sorting
- category browsing
- compact result cards

### Product Detail Projection

One click deeper, the client should fetch a richer object rather than recomputing it on the fly.

Suggested sections:

- overview
- price history summary
- regional availability
- producer list
- input requirements summary
- substitute products
- active world events touching the item

Example response shape:

```json
{
  "item_id": "itm_steel_toe_boots",
  "overview": {
    "name": "Steel-Toe Work Boots",
    "tag_path": ["Product", "Clothing", "Footwear", "Workwear"],
    "quality_ceiling": 82,
    "durability_base": 88,
    "complexity": 46
  },
  "market": {
    "price_last": 82,
    "price_change_7d": 0.09,
    "units_sold_7d": 128000,
    "producer_count": 6
  },
  "regions": [
    {"region": "North", "price": 82, "availability": "tight"},
    {"region": "South", "price": 76, "availability": "normal"}
  ],
  "inputs": [
    {"item": "leather", "share_of_cost": 0.31},
    {"item": "rubber", "share_of_cost": 0.12}
  ]
}
```

That is easy for the client to render and easy for the player to understand.

## Search and Filtering

For a long time, Postgres is enough if the schema is shaped correctly.

Use:

- B-tree indexes for IDs, timestamps, and sort columns
- GIN indexes for `tsvector` search
- trigram indexes for fuzzy name matching
- partitioning for very large event and time-series tables

Only move to a dedicated search engine if you actually outgrow this.

## Time-Series Data

Chart queries should not scan the raw event log every time.

Maintain rollup tables like:

- `price_candle_hourly`
- `price_candle_daily`
- `company_metric_daily`
- `sector_metric_daily`

Example fields for `price_candle_hourly`:

- `item_id`
- `region_id`
- `bucket_start`
- `open_price`
- `high_price`
- `low_price`
- `close_price`
- `units_traded`

These are chart-ready.

## Agent Read Models

The agent should also read projections, not raw tables.

Good projection targets:

- `agent_observation_projection`
- `market_summary_projection`
- `company_alert_projection`

This aligns with the existing observation-packet idea: the agent gets a shaped snapshot, not unrestricted DB access.

## Example: Product Index Click Flow

This is the rough path a player would follow in the client:

### Page 1: Product Index

Backed by `product_index_row`

The player sees:

- product name
- category
- current price
- 7-day trend
- producer count
- availability

### Page 2: Product Detail

Backed by `product_detail_projection`

The player sees:

- product attributes
- price history
- regional markets
- input requirements
- substitutes

### Page 3: Regional Market View

Backed by `product_region_projection`

The player sees:

- regional price
- units sold
- fill rate
- shortage or surplus state
- major producers

### Page 4: Producer Offer

Backed by `product_producer_projection` or direct offer detail

The player sees:

- seller
- exact price
- lead time
- available quantity
- contract options
- facility and logistics context

This is what makes drill-downs feel intuitive: each click moves from summary to context to actor to exact transaction.

## Recommended V1 Stack

If building this soon, the pragmatic default is:

- Postgres for canonical state
- partitioned event tables for `sim_event`
- projection tables updated at epoch close
- Postgres full-text and trigram search for the product index
- compressed checkpoints every N epochs

Do not start with:

- a graph database
- a dedicated event-store product
- Elasticsearch/OpenSearch
- separate OLAP infrastructure

Those may become useful later, but they are not required to get a strong first version.

## Design Rule of Thumb

Write model for correctness.

Read model for the way players think.

If a page or panel exists in the UI, it probably deserves a dedicated projection instead of expecting the frontend to reconstruct it from raw sim tables.
