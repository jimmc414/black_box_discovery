---
description: Initialize Black Box exploration infrastructure for a target system
argument-hint: <target-path>
allowed-tools: Bash, Read, Write, Glob, Grep, AskUserQuestion
---

# Initialize Black Box Exploration

You are initializing a black box exploration for a legacy system. This creates the infrastructure needed for systematic reverse-engineering.

## Your Task

1. **Gather information** about the target system:
   - What type of system is it? (database app, web app, API service)
   - What database does it use? (SQLite, PostgreSQL, MySQL)
   - Where is the database located or how to connect?
   - What is a good name for this target?

2. **Initialize the exploration** using the CLI:

```bash
cd <target-path>
blackbox init . --name "<system-name>" --database <type> --connection "<connection-string>"
```

3. **Verify the structure** was created:
   - Check `blackbox-exploration/` directory exists
   - Verify `.blackbox/config.yaml` has correct settings
   - Confirm infrastructure directories are in place

4. **Capture baseline snapshot** (if database is accessible):

```bash
blackbox snapshot capture --name baseline
```

5. **Report status**:
   - Summarize what was created
   - Note any configuration that needs manual adjustment
   - Suggest next steps (usually `/schema-extract`)

## Important Notes

- The exploration directory is created inside the target path
- Configuration can be manually edited in `.blackbox/config.yaml`
- The baseline snapshot is critical for reset operations
- If database connection fails, help user troubleshoot

## Next Steps After Init

Recommend the user run:
1. `/schema-extract` — To understand the database structure
2. `/blackbox-status` — To verify exploration is working
3. `/blackbox-explore` — To start the main exploration workflow
