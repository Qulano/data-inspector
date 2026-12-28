# Data Pre-flight Inspector

A command-line utility for streaming validation and filtering of structured 4-column CSV files prior to downstream processing.

---

## Input Data Specification

This tool operates strictly within the following input constraints:

- **File Format:** Comma-delimited CSV (`.csv`) encoded in UTF-8. Parsing is performed strictly via `line.strip().split(",")`. Quoted field escaping, embedded commas inside quotes, and alternative delimiters (e.g., `;`, `\t`) are not supported.
- **Header Row:** Mandatory. The first line must contain exactly 4 columns.
- **Fixed Positional Schema:**
  - **Column 0 (`row[0]`):** Primary ID — tracked for duplicates across the file.
  - **Column 1 (`row[1]`):** Name — must not contain numeric digits.
  - **Column 2 (`row[2]`):** Age — all characters must be digits (`str.isdigit()`).
  - **Column 3 (`row[3]`):** Email — basic check requiring both `@` and `.` characters.
- **Row-Level Checks:** Every data row is checked to ensure it has an exact length of 4 columns and contains no empty fields (`""`).
- **Schema Guard Behavior:** If the input file is empty, contains no data rows after the header, or has a header with a column count other than 4, the script prints an error message and exits without generating a diagnostic report.

---

## Validation Rules

1. **Schema Consistency:** Verifies that each row contains exactly 4 comma-separated fields.
2. **Name Format:** Flags any name field containing numeric digits.
3. **Email Syntax:** Flags email fields missing `@` or `.`.
4. **Age Type:** Flags age fields containing non-digit characters.
5. **Completeness:** Flags any row containing empty string values (`""`).
6. **Uniqueness:** Flags duplicate Primary IDs in column 0.

When validation finishes, the script computes the Data Purity percentage as `(clean_rows / total_rows) * 100` and displays a summary panel with total rows checked, total defects found, purity rate, and status (`DATASET VERIFIED [OK]` or `REQUIRES CLEANING [!]`).

---

## Architecture & Complexity

- **Row Processing Buffer — O(1) Space:** `read_dataset()` is implemented as a Python generator (`yield`), and `inspector()` processes the file in a single streaming pass. Valid rows are written directly to disk via an open file handle (or skipped with `contextlib.nullcontext()` when `--clean` is omitted). Neither the input dataset nor the filtered output is accumulated in memory; only the current row resides in the processing buffer.
- **Deduplication Memory — O(U) Space:** Total RAM usage scales linearly with the number of unique non-empty Primary IDs (`U`), which are stored in the `seen_ids` hash set to detect duplicates.
- **Duplicate Lookup & Total Runtime — O(1) per row / O(N) total:** Checking `row[0] in seen_ids` and inserting via `seen_ids.add(row[0])` run in O(1) average time using a hash-table-backed `set` (avoiding O(N) linear scans). As a result, full-file validation runs in O(N) time with respect to the number of rows `N` rather than O(N²).

---

## Tech Stack

- **Python 3.10+** — generators and standard library modules (`sys`, `contextlib.nullcontext`).
- **Rich** (`rich>=13.0.0`) — `rich.print` and `rich.panel.Panel` for terminal output formatting.
- **`requirements.txt`** — dependency specification for installation via `pip`.

---

## Quick Start

### 1. Clone the repository and enter the directory
```bash
git clone https://github.com/Qulano/data-inspector.git
cd data-inspector
```

### 2. Create and activate a virtual environment (recommended)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Command Schema

Invoke the script with the Python interpreter for your OS (`py` on Windows, `python3` on Linux/macOS):

```text
py inspector.py <path_to_csv> [--clean]        # Windows
python3 inspector.py <path_to_csv> [--clean]   # Linux / macOS
```

The interpreter itself is not included in `sys.argv`. The script reads the input file path strictly from `sys.argv[1]` and checks for the cleaning flag via `"--clean" in sys.argv`:

| `sys.argv` Index | Argument | Required | Description |
| :--- | :--- | :--- | :--- |
| `0` | `inspector.py` | Yes | Script filename. |
| `1` | `<path_to_csv>` | Yes | Path to the input 4-column CSV file. |
| `2` | `--clean` | No | Optional flag placed after the file path. Enables streaming export of valid rows to `clean_data.csv` in the current working directory. |

Running without `--clean` operates in diagnostic-only mode (no output files are created or modified).

### 5. Usage Examples

**Windows:**
```powershell
# Diagnostic-only mode on the sample file
py inspector.py dirty_data.csv

# Diagnostic + write valid rows to clean_data.csv
py inspector.py dirty_data.csv --clean

# Run on a custom CSV file
py inspector.py path\to\your_file.csv --clean
```

**Linux / macOS:**
```bash
# Diagnostic-only mode on the sample file
python3 inspector.py dirty_data.csv

# Diagnostic + write valid rows to clean_data.csv
python3 inspector.py dirty_data.csv --clean

# Run on a custom CSV file
python3 inspector.py path/to/your_file.csv --clean
```

---

## Diagnostic Report Preview

- **Dirty Dataset (`REQUIRES CLEANING [!]`):**

<img width="868" height="740" alt="Снимок экрана (88)" src="https://github.com/user-attachments/assets/6747aae6-9133-49d2-9bd2-4304abfbc0d3" />

  - Reports row-level errors with 1-based data row indices.
  - Flags schema mismatches, format violations, empty fields, and duplicate IDs.
  - Prints the summary panel with total defects and calculated Data Purity percentage.

- **Clean Dataset (`DATASET VERIFIED [OK]`):**

<img width="784" height="214" alt="Снимок экрана (89)" src="https://github.com/user-attachments/assets/f5108190-4966-4e13-964b-5de1c08da344" />

  - Confirms zero defects (`100.0%` Data Purity).

