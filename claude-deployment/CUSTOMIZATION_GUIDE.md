# Black Box Discovery Framework - Customization Guide

This guide explains how to customize the framework for different target system implementations.

## Overview

The framework is designed to be **target-agnostic**. Out of the box, it provides:
- Generic exploration methodology (SAD loops)
- Database-focused state capture
- Standard behavioral mapping patterns

To optimize for a specific target, you customize:
1. **System Profile** — What type of system are you exploring?
2. **Domain Vocabulary** — What terms does this domain use?
3. **Operation Patterns** — What operations are typical for this domain?
4. **Validation Rules** — What invariants should always hold?

---

## Quick Start Customization

### Step 1: Choose or Create a Profile

Check `profiles/` for existing profiles:
- `accounting.yaml` — Financial/accounting systems
- `case-management.yaml` — Legal/case management
- `ecommerce.yaml` — E-commerce platforms
- `erp.yaml` — Enterprise resource planning
- `crm.yaml` — Customer relationship management
- `generic.yaml` — Blank template

### Step 2: Copy and Customize

```bash
cp profiles/generic.yaml profiles/my-system.yaml
# Edit my-system.yaml with your specifics
```

### Step 3: Initialize with Profile

```bash
blackbox init . --profile my-system
```

Or manually apply the profile during `/blackbox-init`.

---

## Profile Configuration

### Profile File Structure

```yaml
# profiles/my-system.yaml

profile:
  name: "My Legacy System"
  version: "1.0"
  description: "Description of the target system type"

# Domain-specific terminology
vocabulary:
  # Map generic terms to domain terms
  entity: "record"           # What do you call a data object?
  operation: "transaction"   # What do you call an action?
  status: "state"           # What do you call status fields?

  # Domain-specific entity types
  primary_entities:
    - name: "Invoice"
      table_pattern: "invoice*"
      status_column: "status"
      key_operations: ["create", "post", "void", "pay"]
    - name: "Customer"
      table_pattern: "customer*"
      status_column: "active"
      key_operations: ["create", "update", "deactivate"]

# Expected operation patterns
operations:
  # Common CRUD patterns
  crud_patterns:
    create: ["insert", "new", "add", "create"]
    read: ["get", "fetch", "load", "find", "search"]
    update: ["update", "modify", "edit", "change"]
    delete: ["delete", "remove", "archive", "void"]

  # Domain-specific operation categories
  categories:
    - name: "Financial"
      patterns: ["post", "pay", "refund", "adjust", "reconcile"]
    - name: "Workflow"
      patterns: ["approve", "reject", "submit", "review"]
    - name: "Reporting"
      patterns: ["report", "export", "print", "summary"]

# State machine patterns
state_machines:
  common_patterns:
    - states: ["draft", "pending", "approved", "rejected"]
      type: "approval_workflow"
    - states: ["draft", "posted", "void"]
      type: "document_lifecycle"
    - states: ["open", "closed", "archived"]
      type: "period_status"

# Validation rules (invariants)
invariants:
  financial:
    - name: "balanced_transactions"
      rule: "SUM(debits) == SUM(credits)"
      tables: ["journal_entries", "gl_transactions"]
    - name: "non_negative_balance"
      rule: "balance >= 0"
      tables: ["accounts", "trust_accounts"]

  referential:
    - name: "valid_foreign_keys"
      rule: "All FK references exist"
    - name: "no_orphan_records"
      rule: "Child records have parents"

# Database patterns
database:
  # Table naming conventions
  naming:
    style: "snake_case"  # snake_case, camelCase, PascalCase
    prefixes:
      lookup: ["lkp_", "ref_", "code_"]
      audit: ["audit_", "log_", "history_"]
      junction: ["xref_", "link_", "map_"]

  # Common column patterns
  columns:
    timestamps:
      created: ["created_at", "date_created", "create_date"]
      modified: ["updated_at", "modified_at", "last_modified"]
    status:
      patterns: ["status", "state", "is_active", "active"]
    soft_delete:
      patterns: ["deleted", "is_deleted", "deleted_at"]

# Calculation patterns
calculations:
  common_formulas:
    - name: "line_total"
      pattern: "quantity * unit_price"
    - name: "tax_amount"
      pattern: "subtotal * tax_rate"
    - name: "grand_total"
      pattern: "subtotal + tax - discount"

  rounding:
    default_precision: 2
    method: "ROUND_HALF_UP"  # ROUND_HALF_UP, ROUND_HALF_EVEN, TRUNCATE

# Time-sensitive patterns
temporal:
  periods:
    - type: "fiscal_month"
      close_operations: ["close_period", "lock_period"]
    - type: "fiscal_year"
      close_operations: ["year_end_close", "rollover"]

  scheduled_jobs:
    expected:
      - name: "daily_accruals"
        frequency: "daily"
        time: "00:00"
      - name: "monthly_close"
        frequency: "monthly"
        time: "end_of_month"

# UI patterns (if applicable)
ui:
  type: "web"  # web, desktop, api-only
  patterns:
    forms:
      - type: "data_entry"
        fields: ["header", "lines", "totals"]
      - type: "search"
        fields: ["criteria", "results"]
    workflows:
      - type: "wizard"
        steps: ["select", "configure", "review", "confirm"]
```

---

## Customization Points

### 1. Domain Vocabulary

Update `vocabulary` in your profile to use domain-specific terms. This helps Claude communicate more naturally about the system.

**Example for Healthcare:**
```yaml
vocabulary:
  entity: "patient record"
  operation: "clinical event"
  primary_entities:
    - name: "Patient"
      table_pattern: "patient*"
    - name: "Encounter"
      table_pattern: "encounter*"
    - name: "Claim"
      table_pattern: "claim*"
```

### 2. Operation Discovery Hints

Tell the framework what operations to look for:

```yaml
operations:
  categories:
    - name: "Clinical"
      patterns: ["admit", "discharge", "transfer", "order", "administer"]
    - name: "Billing"
      patterns: ["charge", "bill", "submit", "adjudicate", "collect"]
```

### 3. State Machine Templates

Define expected state machines for faster extraction:

```yaml
state_machines:
  common_patterns:
    - entity: "Claim"
      states: ["created", "submitted", "adjudicated", "paid", "denied", "appealed"]
      type: "claim_lifecycle"
```

### 4. Invariants

Define rules that should always hold:

```yaml
invariants:
  clinical:
    - name: "valid_diagnosis"
      rule: "All diagnosis codes exist in ICD table"
    - name: "consent_required"
      rule: "Procedures require consent record"
```

### 5. Calculation Patterns

Hint at expected formulas:

```yaml
calculations:
  common_formulas:
    - name: "allowed_amount"
      pattern: "contracted_rate * units"
    - name: "patient_responsibility"
      pattern: "allowed - insurance_paid"
```

---

## Creating a New Profile

### Template

Start with `profiles/generic.yaml`:

```yaml
profile:
  name: "Generic System"
  version: "1.0"
  description: "Blank template for customization"

vocabulary:
  entity: "record"
  operation: "action"
  primary_entities: []

operations:
  crud_patterns:
    create: ["create", "insert", "add", "new"]
    read: ["get", "find", "search", "list"]
    update: ["update", "edit", "modify"]
    delete: ["delete", "remove"]
  categories: []

state_machines:
  common_patterns: []

invariants: {}

database:
  naming:
    style: "snake_case"
  columns:
    timestamps:
      created: ["created_at"]
      modified: ["updated_at"]

calculations:
  common_formulas: []
  rounding:
    default_precision: 2
    method: "ROUND_HALF_UP"

temporal:
  periods: []
  scheduled_jobs:
    expected: []
```

### Customization Checklist

- [ ] Set `profile.name` and `description`
- [ ] Define `vocabulary.primary_entities` for main data objects
- [ ] Add domain-specific `operations.categories`
- [ ] Define expected `state_machines.common_patterns`
- [ ] Add critical `invariants`
- [ ] Document known `calculations.common_formulas`
- [ ] Configure `database.naming` conventions
- [ ] Note expected `temporal.scheduled_jobs`

---

## Using Profiles

### During Initialization

```bash
# CLI
blackbox init . --name "My System" --profile accounting

# Or in Claude Code
/blackbox-init
# When prompted, specify the profile
```

### Loading a Profile

Profiles are loaded from:
1. `./blackbox-exploration/.blackbox/profile.yaml` (project-specific)
2. `~/.claude/profiles/<name>.yaml` (user profiles)
3. Built-in profiles in the package

### Profile in Commands

Commands automatically use the loaded profile to:
- Suggest relevant operations to investigate
- Apply domain-specific invariants
- Use correct terminology in reports
- Prioritize domain-relevant unknowns

---

## Extending the Framework

### Adding Custom Commands

Create new commands in `~/.claude/commands/`:

```markdown
---
description: Domain-specific command for [YOUR DOMAIN]
allowed-tools: Bash, Read, Write, Task
---

# [Command Name]

[Instructions using profile vocabulary and patterns]
```

### Adding Custom Agents

Create new agents in `~/.claude/agents/`:

```markdown
# [Agent Name] Agent

You are a specialist in [DOMAIN] systems.

## Domain Context

[Domain-specific knowledge and patterns]

## Your Mission

[Specialized tasks for this domain]
```

### Custom Validation Rules

Add to `invariants` in your profile, then reference in `/validate`:

```yaml
invariants:
  custom:
    - name: "my_business_rule"
      rule: "description of rule"
      sql: "SELECT ... WHERE violation"
```

---

## Profile Library

### Available Profiles

| Profile | Use Case | Key Features |
|---------|----------|--------------|
| `generic` | Any system | Blank template |
| `accounting` | Financial systems | GL, AP, AR patterns |
| `case-management` | Legal, support | Case lifecycle, parties |
| `ecommerce` | Online retail | Orders, inventory, payments |
| `erp` | Enterprise systems | Multi-module, complex workflows |
| `crm` | Customer systems | Contacts, opportunities, activities |
| `healthcare` | Medical systems | Patients, encounters, claims |

### Contributing Profiles

If you create a useful profile, consider contributing it:
1. Generalize system-specific details
2. Document the target domain
3. Include example invariants
4. Test with at least one real system

---

## Best Practices

### 1. Start Generic, Specialize Incrementally

Begin with the generic profile, then add customizations as you discover patterns.

### 2. Document Discoveries

As you explore, update your profile with:
- New entity types discovered
- Operation patterns found
- State machines extracted
- Formulas reverse-engineered

### 3. Version Your Profile

Track profile changes alongside your exploration:
```yaml
profile:
  version: "1.3"  # Increment as you learn
  changelog:
    - "1.3: Added trust accounting invariants"
    - "1.2: Documented fee calculation formulas"
    - "1.1: Added case status state machine"
```

### 4. Share Within Teams

Profiles capture institutional knowledge. Share them across team members working on similar systems.
