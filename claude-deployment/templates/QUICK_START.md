# Quick Start Template

Use this template to begin exploring a new black box system.

## Step 1: System Identification

**Target System Name:** _______________

**System Type:** (check one)
- [ ] Database Application
- [ ] Web Application
- [ ] Desktop Application
- [ ] API Service
- [ ] Other: _______________

**Primary Domain:** (check one)
- [ ] Accounting/Financial
- [ ] Case/Matter Management
- [ ] E-Commerce/Retail
- [ ] CRM/Sales
- [ ] Healthcare
- [ ] Other: _______________

## Step 2: Access Inventory

**Database Access:**
- [ ] Read access to production data
- [ ] Read/write access to sandbox/test environment
- Database type: _______________
- Connection method: _______________

**UI Access:**
- [ ] Full UI access
- [ ] Admin UI access
- [ ] API access
- [ ] No UI (database only)

**Environment:**
- [ ] Isolated sandbox available
- [ ] Can reset to known state
- [ ] Can capture snapshots
- Reset method: _______________

## Step 3: Profile Selection

Based on domain, choose profile:
- `generic.yaml` — Unknown/unique system
- `accounting.yaml` — Financial systems
- `case-management.yaml` — Case tracking
- `ecommerce.yaml` — Online retail
- `crm.yaml` — Customer management

Selected profile: _______________

## Step 4: Initialize

```bash
# Install the framework
pip install -e /path/to/black_box_discovery

# Initialize exploration
cd /path/to/target/system
blackbox init . --name "TARGET_NAME" --database DATABASE_TYPE --connection "CONNECTION_STRING"
```

## Step 5: Configure

Edit `.blackbox/config.yaml`:

```yaml
version: "1.0"

target:
  name: "YOUR_SYSTEM_NAME"
  type: "database-app"
  description: "Brief description"

database:
  type: "sqlite"  # or postgres, mysql
  connection: "your_connection_string"
  backup_before_experiment: true

sandbox:
  strategy: "database-copy"
  reset_command: null  # or custom command

exploration:
  snapshot_format: "json"
  diff_sensitivity: "field"
```

## Step 6: Capture Baseline

```bash
blackbox snapshot capture --name baseline
```

## Step 7: Begin Exploration

In Claude Code:

```
/blackbox-explore
```

Follow the orchestrator's guidance.

## Step 8: Discovery Sequence

Typical order:

1. **Schema Discovery**
   ```
   /schema-extract
   ```

2. **Data Archaeology**
   ```
   /data-archaeology
   ```

3. **Operation Discovery**
   ```
   /discover-operations
   ```

4. **Behavioral Mapping** (for each operation)
   ```
   /investigate-operation "Operation Name"
   ```

5. **Unknown Hunting**
   ```
   /hunt-unknowns
   ```

6. **Validation**
   ```
   /validate
   ```

## Step 9: Track Progress

Check status regularly:

```bash
blackbox status
```

Or in Claude Code:
```
/blackbox-status
```

## Notes

Use this space for initial observations:

**Key Tables Identified:**
-
-
-

**Main Operations Observed:**
-
-
-

**Open Questions:**
-
-
-

**Anomalies Noted:**
-
-
-
