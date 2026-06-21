# DuckForge 🦆🔨

> Forge a complete DuckDB data stack from three independent open-source tools.
> **Duckle** (ETL) + **DuckQuery** (Query) + **Shaper** (Visualize) — one DuckDB file, zero format conversion.

---

## What

Three solo developers independently built tools on DuckDB:

| Tool | Role | What It Does |
|------|------|-------------|
| [Duckle](https://github.com/ducklelabs/duckle) | **Data In** | 290+ connectors, visual ETL pipelines, local AI assistant |
| [DuckQuery](https://github.com/Chenkeliang/duckdb-query) | **Data Explore** | AI SQL workbench, federated query pushdown, MCP server |
| [Shaper](https://github.com/taleshape-com/shaper) | **Data Out** | SQL→dashboard engine, embedded analytics, PDF reports |

They don't know each other exist. But they share DuckDB as their engine. DuckForge is the glue — a thin layer of path conventions and automation that turns three independent tools into one cohesive stack.

```
Duckle (ETL)  ──→  DuckDB  ←── DuckQuery (Query)
                         ↓
                      Shaper (Dashboards)
```

---

## Quickstart

```bash
# 1. Clone & init
git clone https://github.com/xxx/duckforge && cd duckforge
./forge init

# 2. Start services
./forge up

# 3. Open Duckle desktop app → point workspace to ./pipelines/
#    Build a pipeline that writes to ./data/warehouse.duckdb

# 4. After the pipeline runs:
./forge refresh               # DuckQuery sees new tables, Shaper redeploys

# 5. Convert a query to a dashboard:
./forge sql2dash queries/weekly.sql bar "Weekly Active Users"
```

---

## Commands

| Command | What It Does |
|---------|-------------|
| `forge init` | Scaffold a new project |
| `forge up` | Start DuckQuery + Shaper via docker compose |
| `forge down` | Stop everything |
| `forge refresh` | After Duckle runs: refresh metadata → redeploy dashboards |
| `forge sql2dash <sql> <chart> <title>` | Convert DuckQuery SQL → Shaper `.dashboard.sql` |
| `forge status` | Show services, DuckDB size, table count |

---

## Project Layout

```
duckforge/
├── forge                    # CLI (the glue)
├── .duckforge.yaml          # Shared config
├── docker-compose.yml       # DuckQuery + Shaper
├── scripts/
│   └── sql2dashboard.py     # SQL → .dashboard.sql converter
├── pipelines/               # Duckle pipeline files
├── queries/                 # DuckQuery saved queries
├── dashboards/              # Shaper .dashboard.sql files
└── data/                    # Shared DuckDB (mounted volume)
    └── warehouse.duckdb
```

---

## Architecture

```
┌──────────────────┐
│  Duckle (Desktop) │  Runs on host. Pipelines in ./pipelines/
│  host app         │  Output → ./data/warehouse.duckdb
└────────┬─────────┘
         │
         ▼
┌────────────────────┐
│   Shared DuckDB     │  ./data/warehouse.duckdb
│   (Docker volume)   │  All three tools read/write the same file
└──┬──────────────┬───┘
   │              │
   ▼              ▼
┌──────────┐  ┌──────────┐
│DuckQuery │  │  Shaper  │  Docker containers
│ :48000   │  │  :5454   │  Both mount ./data/
└──────────┘  └──────────┘
```

---

## Why Not Just Use One Tool?

Because each tool does ONE thing well:

- Duckle's 290+ connectors beat any SQL workbench's import UI
- DuckQuery's federated pushdown optimizer has no equivalent in Shaper
- Shaper's embedded analytics and PDF reports have no equivalent in a query tool

Together they cover the full pipeline without any of the bloat of an all-in-one platform.

---

## Limitations

- **Duckle is desktop-only** — no headless CLI (yet). Refresh requires manual trigger.
- **Three solo projects** — bus factor of 1 for each tool.
- **No formal integration** — DuckForge is path conventions + shell scripts, not an API.
- **Single-node** — no distributed DuckDB. Good for teams of 1-10.

---

## License

MIT — same as the tools it glues together.
