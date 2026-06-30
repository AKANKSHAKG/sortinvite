# Sorted, With Love

A sorting-algorithm trainer disguised as a series of wedding invitations.

Each algorithm gets two pages:
1. **The Invitation** — a white, floral-bordered concept page explaining the
   algorithm's idea in plain language (no code), styled like a wedding invite.
2. **The Ceremony** — the actual game. You're shown the array and, step by
   step, you make every real decision the algorithm would make (swap or
   keep, shift or insert, left-of-pivot or right-of-pivot, take-left or
   take-right) before the game reveals the correct move and applies it.

Covers: Bubble Sort, Selection Sort, Insertion Sort, Quick Sort, Merge Sort.

## Stack
- Backend: Flask. Each algorithm is implemented as a real Python function
  that runs on a random array and records every decision point it makes —
  that recorded list of steps *is* the game data, so the gameplay can never
  drift from what the algorithm actually does.
- Frontend: vanilla HTML/CSS/JS. One generic "step player" in `round.js`
  drives all five algorithms; only the prompts/options differ.

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5001

## Project structure
```
sortinvite/
├── app.py                  # step generators for all 5 algorithms + routes
├── requirements.txt
├── static/
│   ├── invite.css           # wedding-invitation theme (home + concept pages)
│   ├── round.css            # game round theme (bars, prompts, options)
│   └── round.js              # generic step player driving all algorithms
└── templates/
    ├── home.html
    ├── concept.html
    ├── floral_vine.html      # reusable SVG decoration, included left+right
    └── round.html
```

## How the engine works
Each `build_*_steps(arr)` function in `app.py` runs the real algorithm on a
copy of the array and, at every decision point, records:
- `arrayBefore` / `arrayAfter` — full array snapshots
- `highlight` — which bar indices are involved in this decision
- `range` — the current active sub-range (for divide & conquer algorithms)
- `options` / `correct` — what the player can choose, and the right answer
- `explanation` — shown after the player answers

`kind: "decision"` steps require player input; `kind: "auto"` steps (like
placing a pivot or the final insert) just play out with a short explanation,
since there's no real choice to make there.

Stars/accuracy are based on how many decision steps you got right, not on
the final array — since the engine always applies the *correct* action
regardless of your answer, the array is guaranteed to end up sorted either
way (this is a trainer, not a fail state).

## Tuning
- Array size/range: `random_array()` in `app.py` (default: 7 distinct values
  between 2–60).
- Star thresholds: `finish()` in `round.js`.
- Wording/vows for each algorithm: the `ALGORITHMS` dict in `app.py`.
