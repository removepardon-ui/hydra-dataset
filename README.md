# WARNING!! VIBE CODED!!
## Hydra Dataset Builder

Build a searchable dataset from [Hydra](https://hydra.launcher/) JSON source links.

## What this does

Downloads game download links from 62+ Hydra JSON sources, normalizes them into a common schema, deduplicates, and exports to JSON, CSV, and SQLite for fast searching.

## Files

| File | Purpose |
|------|---------|
| `build_dataset.py` | Downloads all JSON sources and builds the dataset |
| `search.py` | CLI tool to search the built dataset |
| `requirements.txt` | Python dependencies |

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

## CLI Options (`search.py`)

| Option | Description | Example |
|--------|-------------|---------|
| `QUERY` (positional) | Search keyword to match against game titles (case-insensitive, partial match) | `python search.py "elden ring"` |
| `--limit N` | Maximum number of results to return (default: 20) | `python search.py "cyberpunk" --limit 10` |
| `--interactive` / `-i` | Interactive search mode — type queries repeatedly until you quit | `python search.py --interactive` |

### Search Examples

```bash
python search.py "cyberpunk" --limit 10
python search.py "elden ring" --limit 20
python search.py --interactive
```

## Updating / Rebuilding the Dataset JSON

To refresh the dataset with the latest game entries from all 62 source URLs:

```bash
python build_dataset.py
```

This will:
1. Re-download all JSON sources from the URL list in `C:\Users\john\Downloads\Untitled-1.md`
2. Normalize, deduplicate, and sort all entries
3. Regenerate `output/all_games.json`, `output/all_games.csv`, and `output/all_games.db`

You can re-run this anytime to pick up new games or updated download links.

## Notes

- 5 source URLs (`hydrasources.su`) failed due to DNS resolution issues — this is on the source side, not the script.
- Large output files are excluded from git via `.gitignore`.
