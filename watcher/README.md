# AI Employee Watcher - Setup Guide

## First Time Setup

### Step 1: Install UV (if not installed)
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Step 2: Install dependencies
```powershell
cd C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\watcher
uv sync
```

### Step 3: Configure .env
The `.env` file is already created with default values.
To enable real file processing, change `DRY_RUN=true` to `DRY_RUN=false`.

### Step 4: Run the watcher
```powershell
# Run filesystem watcher only
uv run python filesystem_watcher.py

# OR run full orchestrator (watcher + approval monitor)
uv run python orchestrator.py
```

## How It Works

1. Drop any file into `AI_Employee_Vault/Inbox/`
2. Watcher detects it instantly
3. Creates `ACTION_<filename>_<timestamp>.md` in `Needs_Action/`
4. Claude Code reads it and processes it via `/process-inbox` skill

## DRY_RUN Mode

- `DRY_RUN=true` (default) → Detects files, logs them, does NOT copy/move
- `DRY_RUN=false` → Full processing enabled

## Running with PM2 (Keep alive after terminal closes)

```powershell
npm install -g pm2
pm2 start orchestrator.py --interpreter python
pm2 save
pm2 startup
```
