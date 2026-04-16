# Ellsberg Paradox Experiment — Desktop Application

A PyQt6-based desktop application replicating the classic **Ellsberg Paradox (1961)** experimental design in a structured, participant-ready workflow. The tool automates condition assignment, guides participants through informed consent and demographics, presents the urn-selection task, and records all response data to CSV for downstream analysis.

## Overview

The Ellsberg Paradox demonstrates that people systematically prefer known probabilities over unknown ones — a violation of expected utility theory. This application operationalises that paradigm with three between-subjects conditions varying the size of the *ambiguous* urn (2, 10, or 100 marbles), alongside a *known* urn always holding exactly one red and one blue marble in equal proportion.

Participants choose between the known urn and the ambiguous urn, with their marble draw (blue = win, red = loss) determining whether they proceed to a secondary lottery task.

## Features

- **Automated condition allocation** — sequential round-robin assignment across the three conditions (2 / 10 / 100 marbles), persisted across sessions via a state file so that counterbalancing is maintained even when the app is restarted between participants.
- **Randomised urn position** — the known urn is randomly assigned to the left or right position on each run, controlling for side-preference biases.
- **Full experimental workflow** — multi-page stacked UI covering an information/debrief scroll gate, a 6-item consent form with yes/no validation, a demographics page (date of birth, gender, luck belief), and the main urn-selection task.
- **Consent gating** — participants who do not give full consent are routed to an early-exit page; those who consent continue to the main task.
- **Dynamic condition display** — instruction text and urn labels update at runtime to reflect the participant's allocated condition and urn position.
- **Lottery secondary task** — win-outcome participants access an animated lottery widget before completing the study.
- **CSV data logging** — all responses (participant ID, age, gender, condition, urn position, selected urn, marble colour) are appended to `experiment_results.csv`. The file is created with a header row on first run and appended on subsequent runs; participant IDs are derived from existing row counts to ensure continuity.
- **Auto-restart** — on finish, the application re-launches via `os.execl` to reset state cleanly for the next participant without requiring manual intervention.

## File Structure

```
├── v5.py                        # Main application logic
├── gamev2.ui                    # Qt Designer UI file (all pages/widgets)
├── urn-removebg-preview.png     # Urn image asset
├── lottery.gif                  # Animated lottery GIF
├── experiment_results.csv       # Auto-generated data output (created on first run)
└── last_allocated_condition.txt # Persisted condition counter (created on first run)
```

## Requirements

- Python 3.9+
- PyQt6

Install dependencies:

```bash
pip install PyQt6
```

## Running the Application

```bash
python v5.py
```

Ensure `gamev2.ui`, `urn-removebg-preview.png`, and `lottery.gif` are in the same directory as `v5.py`.


## Experimental Design

| Parameter | Detail |
|---|---|
| Design | Between-subjects |
| Conditions | 3 (2 / 10 / 100 marbles in ambiguous urn) |
| Assignment | Sequential round-robin |
| Known urn | Always 1 red + 1 blue marble (50/50) |
| Ambiguous urn | Random ratio drawn at runtime |
| Urn position | Randomly counterbalanced per session |
| Outcome | Blue marble = win → lottery; Red marble = loss → debrief |


## Data Output

`experiment_results.csv` columns:

| Column | Description |
|---|---|
| `Participant ID` | Auto-incremented integer |
| `Age` | Date of birth as entered |
| `Gender` | Selected from dropdown |
| `Condition` | `0` = 2 marbles, `1` = 10 marbles, `2` = 100 marbles |
| `Urn Position` | `1` = known urn on left, `0` = known urn on right |
| `Selected Urn` | `1` = known urn chosen, `0` = ambiguous urn chosen |
| `Marble Color` | `red` or `blue` |

## Notes

- The app is designed for **in-lab, experimenter-supervised** data collection on a shared machine. Each participant session begins immediately after the previous one finishes, with state managed automatically.
- Condition allocation state persists in `last_allocated_condition.txt`. Delete this file to reset the counter.
- To clear all collected data, delete `experiment_results.csv` — it will be recreated with a fresh header on next launch.
