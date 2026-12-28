# Hydra Dataset Builder

Build a searchable dataset from [Hydra](https://hydra.launcher/) JSON source links.

## What this does

Downloads game download links from 62+ Hydra JSON sources, normalizes them into a common schema, deduplicates, and exports to JSON, CSV, and SQLite for fast searching.

## Files

| File | Purpose |
|------|---------|
| `build_dataset.py | Fownloads all JSON sources and builds the dataset |
| `search.py | CLI tool to search the built dataset |
| requirements.txt` | Python dependencies |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/removepardon-ui/hydra-dataset.git
cd hydra-dataset

# Install dependencies
pip install -r requirements.txt

# Build the dataset (downloads ~62 JSON sources, may take several minutes)
python build_dataset.py

# Search the dataset
python search.py "elden ring"
python search.py --interactive
```

## Output

The build script generates three files in the `output/` folder (gitignored, not committed):

- `all_games.json` — full dataset (761 MB)
- `all_games.csv` — flat CSV export (644 MB)
- `all_games.db` — SQLite database with indexes (876 MB)

## Search Examples

```bash
python search.py "cyberpunk" --limit 10
python search.py "elden ring" --limit 20
python search.py --interactive
```

## Notes

- 5 source URLs (`hydrasources.su`) failed due to DNS resolution issues — this is on the source side, not the script.
- Re-run `build_dataset.py` anytime to refresh the dataset.
- Large output files are excluded from git via `.gitignore`.