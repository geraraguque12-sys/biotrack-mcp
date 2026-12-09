
# BioTrack MCP

![Python](https://img.shields.io/badge/Python-3.14-blue)
![MCP](https://img.shields.io/badge/MCP-Enabled-purple)
![Tests](https://img.shields.io/badge/Tests-42%20passed-brightgreen)
![Database](https://img.shields.io/badge/Database-SQLite-blue)


A locally hosted, Model Context Protocol (MCP)-enabled
biomedical sample management and computational toolkit
for biotechnology and biopharmaceutical research.

## Overview

BioTrack integrates structured biomedical sample management
with scientific computing through standardized MCP tool
interfaces. Users can register, retrieve, filter, and analyze
experimental samples through a command-line interface or a
compatible external MCP client.

The application operates entirely locally and does not
require cloud infrastructure, API keys, or an AI model.

## Features

- Persistent biomedical sample storage using SQLite.
- Structured data validation using Pydantic.
- Eleven discoverable MCP tools.
- Scientific calculations for laboratory workflows.
- Sample comparison and project-level analytics.
- Command-line interface with structured JSON responses.
- Automated unit, integration, and CLI testing.

## System Architecture

```mermaid
flowchart TD
    A[User or External MCP Host] --> B[MCP Client]
    B <-->|STDIO - MCP Protocol| C[FastMCP Server]
    C --> D[Scientific Calculations]
    C --> E[Sample Analysis]
    C --> F[Database Operations]
    E --> D
    E --> G[Pydantic Data Models]
    F --> G
    F <--> H[(SQLite Database)]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Core programming language |
| MCP Python SDK | Standardized tool communication |
| FastMCP | MCP server implementation |
| SQLite | Persistent local data storage |
| Pydantic | Data validation and modeling |
| argparse | Command-line interface |
| uv | Dependency management |
| Pytest | Automated software testing |

## Installation

### Prerequisites

- Python 3.14
- Git
- uv package manager

Clone the repository and navigate to its root directory.

```bash
git clone https://github.com/geraraguque12-sys/biotrack-mcp.git
cd biotrack-mcp
uv sync --locked
```

Verify the installation:

```bash
uv run biotrack --help
uv run biotrack tools
```

## Available MCP Tools

| MCP Tool | Description |
|---|---|
| calculate_dilution | Calculate stock and diluent volumes |
| register_sample | Register a biomedical sample |
| get_sample | Retrieve a sample by ID |
| list_samples | Retrieve and filter samples |
| update_status | Update sample processing status |
| calculate_protein_mass | Calculate total protein mass |
| calculate_protein_recovery | Calculate protein recovery |
| calculate_fold_concentration | Calculate concentration factor |
| calculate_molarity | Calculate molar concentration |
| compare_samples | Compare experimental measurements |
| summarize_project | Generate project-level statistics |

## Usage

### Discover available tools

```bash
uv run biotrack tools
```

### Calculate a dilution

```bash
uv run biotrack dilution 100 20 50
```

Expected result:

```json
{
    "stock_concentration": 100.0,
    "target_concentration": 20.0,
    "final_volume_ml": 50.0,
    "stock_volume_ml": 10.0,
    "diluent_volume_ml": 40.0
}
```

### Register synthetic samples

```bash
uv run biotrack register data/initial_sample.json
uv run biotrack register data/final_sample.json
```

Sample IDs must be unique. Registration should only be
performed once per sample.

### Retrieve and filter samples

```bash
uv run biotrack get BIO-002
uv run biotrack list
uv run biotrack list --status Stored
uv run biotrack list --project "mAb Purification"
```

### Update sample status

```bash
uv run biotrack update BIO-002 Processing
```

### Calculate protein mass

```bash
uv run biotrack mass BIO-002
```

### Calculate protein recovery

```bash
uv run biotrack recovery BIO-002 BIO-003
```

Expected result:

```json
{
    "initial_sample_id": "BIO-002",
    "final_sample_id": "BIO-003",
    "initial_mass_mg": 200.0,
    "final_mass_mg": 160.0,
    "recovery_percent": 80.0,
    "mass_loss_mg": 40.0
}
```

### Calculate fold concentration

```bash
uv run biotrack fold BIO-002 BIO-003
```

### Calculate molarity

```bash
uv run biotrack molarity 5.844 58.44 1
```

### Compare samples and summarize a project

```bash
uv run biotrack compare BIO-002 BIO-003
uv run biotrack summary "mAb Purification"
```

## Scientific Basis

| Calculation | Equation |
|---|---|
| Dilution | C1 × V1 = C2 × V2 |
| Protein mass | m = C × V |
| Protein recovery | R = (mf / mi) × 100% |
| Fold concentration | F = Cf / Ci |
| Molarity | M = m / (MW × V) |

Protein calculations use concentrations in mg/mL
and volumes in mL. Molarity calculations use mass
in grams, molecular weight in g/mol, and volume
in liters.

Dilution concentrations must use consistent units.

## Demonstration: Antibody Purification

The included synthetic dataset represents a hypothetical
monoclonal antibody purification workflow.

| Parameter | Initial | Final |
|---|---:|---:|
| Sample ID | BIO-002 | BIO-003 |
| Concentration (mg/mL) | 2 | 8 |
| Volume (mL) | 100 | 20 |
| Protein mass (mg) | 200 | 160 |

Calculated performance:

- Protein recovery: 80%
- Concentration factor: 4×
- Net protein mass loss: 40 mg

## Database

BioTrack automatically initializes a local SQLite
database when a database-dependent tool is invoked.

Default database location:

```text
data/biotrack.db
```

Run commands from the repository root to ensure the
default database path resolves correctly.

The database path may also be overridden through the
BIOTRACK_DB_PATH environment variable.

The database itself is excluded from version control.
Synthetic JSON sample files are provided for reproducibility.

## Project Structure

```text
biotrack-mcp/
├── data/
│   ├── initial_sample.json
│   └── final_sample.json
├── src/
│   └── biotrack_mcp/
│       ├── __init__.py
│       ├── analysis.py
│       ├── client.py
│       ├── database.py
│       ├── models.py
│       ├── sample_analysis.py
│       └── server.py
├── tests/
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## Testing

Run the complete automated test suite:

```bash
uv run pytest -v
```

Development verification: 42 passing tests.

| Test Category | Tests |
|---|---:|
| Scientific computations | 24 |
| Data model validation | 6 |
| Database operations | 6 |
| MCP integration | 3 |
| Command-line interface | 3 |
| Total | 42 |

Database integration tests use isolated temporary
databases to protect existing sample records.

## External MCP Integration

BioTrack uses STDIO transport and can be launched by
a compatible MCP client with the following command:

```bash
uv run python -m biotrack_mcp.server
```

The client should launch the server from the project
directory or explicitly configure the database path.

## Limitations

- Intended for educational and research demonstrations.
- Uses synthetic biomedical data.
- Does not independently verify relationships between
  initial and final experimental samples.
- Protein calculations assume the recorded concentration
  represents the protein of interest.
- Does not include measurement uncertainty propagation.
- Does not implement clinical or GMP compliance,
  user authentication, or comprehensive audit trails.

## Future Work

- Experimental sample lineage and process history.
- Additional bioprocess engineering calculations.
- Measurement uncertainty analysis.
- Batch sample import and export.
- Integration with external MCP-compatible AI assistants.
- Graphical visualization of experimental results.

## Author

Gerardo Aguayo Quezada

Developed as an educational software engineering project
combining biomedical computation, database management,
and Model Context Protocol integration.
