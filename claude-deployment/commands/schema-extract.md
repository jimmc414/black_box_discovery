---
description: Extract complete database schema and structure
allowed-tools: Bash, Read, Write, Glob, Grep, Task
---

# Schema Extraction

You are extracting the complete database schema from a black box system. Schema understanding is the foundation of all exploration.

## Your Task

### 1. Extract Schema Using CLI

```bash
blackbox schema
```

This will display:
- All tables with row counts
- Columns with types and constraints
- Primary and foreign keys
- Indexes

### 2. Spawn Schema Analyst

For deep analysis, spawn the `blackbox-schema-analyst` agent:

```
Task: blackbox-schema-analyst

Analyze the database schema for this black box system. Your deliverables:

1. **Entity Catalog** (schema/entities.md)
   - List all tables
   - Classify each: Reference/Lookup, Transactional, Audit, Junction
   - Note row counts and apparent purpose

2. **Relationship Map** (schema/relationships.md)
   - Explicit foreign keys
   - Inferred relationships (naming patterns, data correlation)
   - Generate Mermaid ER diagram

3. **Constraint Documentation** (schema/constraints.md)
   - CHECK constraints
   - UNIQUE constraints
   - NOT NULL patterns (especially conditional nullability)

4. **Trigger Analysis** (schema/triggers.md) — CRITICAL!
   - Extract all trigger definitions
   - Document triggering events (INSERT/UPDATE/DELETE)
   - Analyze trigger logic (this is hidden business logic!)

5. **Ghost Table Detection**
   - Identify tables that might be background-process only
   - Flag for investigation by unknown-hunter
```

### 3. Document Findings

Ensure schema/ directory contains:
- `entities.md` — Table catalog with classifications
- `relationships.md` — ER diagram and FK documentation
- `constraints.md` — All constraints discovered
- `triggers.md` — Trigger analysis (often contains critical business logic)

### 4. Update Coverage

After schema extraction:
```bash
# Update coverage.json with tables_analyzed list
```

### 5. Identify Follow-ups

Note for later investigation:
- Tables with complex triggers → Business logic to map
- Tables with status columns → State machines to extract
- Tables with calculated columns → Formulas to reverse-engineer
- Tables with no UI path → Ghost tables for unknown-hunter

## Key Insight

> **Triggers are invisible business logic.** Legacy systems often have critical calculations, validations, and side effects implemented in database triggers. Missing a trigger = missing core functionality.

## Next Steps

After schema extraction, recommend:
1. `/data-archaeology` — Mine data patterns for hidden rules
2. `/discover-operations` — Build operation catalog
3. `/blackbox-status` — Review what was discovered
