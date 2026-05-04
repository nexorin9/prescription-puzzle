# Prescription Compliance Puzzle

Using a collectible card/combo package metaphor, this CLI puzzle game challenges players to select drugs that "can be added to the same prescription" or identify "mutually exclusive" ones based on patient diagnosis and already-selected medications. Through a score-based level progression learning path, pharmacy managers can master prescription compliance rules while playing.

## Project Overview

This is a prescription compliance-focused CLI game where players act as pharmacy assistants, learning drug contraindication rules through simulated prescription authoring.

### Core Gameplay

1. **Select Addable Drugs**: Choose medications from a candidate list that can be combined with the current prescription
2. **Mark Exclusive Drugs**: Identify and flag medications with mutual contraindications to the current prescription
3. **Scoring Levels**: Progress through 28 levels of increasing difficulty, learning medication standards across different clinical scenarios

### Game Features

- **Collectible Card Style**: Each drug displayed as an ASCII art card
- **Clinical Scenario Simulation**: Each level includes patient diagnosis, chief complaint, and medical history
- **Instant Feedback**: Correct answers show explanation; wrong answers display correct contraindication relationships
- **Progress Persistence**: Supports save, leaderboard, and learning report generation

## Installation

```bash
# Clone repository
git clone <repository-url>
cd prescription-puzzle

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Run game
python -m prescription_puzzle
```

## Quick Start

```bash
python -m prescription_puzzle
```

### Controls

- **Arrow Keys**: Navigate selection
- **Number Keys 1-9**: Quick drug selection
- **Enter**: Confirm selection
- **Esc**: Return to previous level

## Project Structure

```
prescription-puzzle/
├── prescription_puzzle/    # Main code package
│   ├── __main__.py        # Entry point
│   ├── main.py             # Main logic
│   ├── rules/             # Rule engine
│   ├── game/               # Game engine
│   ├── cli/                # UI rendering
│   └── reports/            # Learning reports
├── data/                   # Game data
│   ├── drug_rules.json     # Drug contraindication rules
│   └── levels.json         # Level configuration
└── templates/             # Template files
```

## Game Rules

### Contraindication Types

- **Absolute Contraindication**: Two drugs cannot be used together
- **Use with Caution**: Combined use requires monitoring
- **Duplicate Therapy**: Same-class drugs cannot be stacked

### Risk Levels

- 🔴 High Risk: May cause serious adverse events
- 🟡 Medium Risk: Requires close monitoring
- 🟢 Low Risk: Routine caution

## Development

```bash
# Run tests
pytest tests/ -v

# Generate test data
python scripts/generate_test_data.py

# View quick start guide
cat data/quickstart.md
```

## Tech Stack

- Python 3.10+
- curses (cross-platform terminal UI)
- Pydantic (data validation)
- JSON (data storage)