# GRADIENT BOXER v3 — BALLS TO THE WALL

Full-throttle SNES **Super Punch-Out!!** style TUI for training orchestrators.

## What’s new in v3
- **Dense multi-line pixel-art ASCII** (much taller & chunkier)
- 5-pose loading warm-up (ready → bounce → star jump → land → jab)
- 4 good frames (star punch / uppercut / body blow / counter)
- 4 bad frames (hit / dizzy stars / cover-up / on the ropes)
- Dynamic HP bars + start/best loss tracking
- Proper ring header + Doc Louis flavor text
- Refined win/lose decision logic

## Quick start
```bash
python3 boxer_tui.py
python3 boxer_tui.py --fast
```

## Integrate
```python
from boxer_tui import BoxerArena

arena = BoxerArena(speed=0.12)
arena.banner("My Orchestrator")
arena.loading(duration=3.5, message="Loading model + CUDA kernels...")

for i, loss in enumerate(losses):
    arena.train_step(loss=loss.item(), lr=lr, epoch=epoch, step=i)

arena.finish(won=True, final_loss=final, message="Exported.")
```

## Metaphor
| Signal            | Visual                     | Tagline              |
|-------------------|----------------------------|----------------------|
| Loss falling      | Star punch / uppercut / counter | DOMINATING ★★★     |
| Loss rising       | Stars around head / cover-up / ropes | ON THE ROPES   |
| Good run end      | Full KO + trophy           | ★★★★★ KNOCKOUT!!!   |
| Bad run end       | You get KO’d               | ✗✗✗ YOU GOT KO'd    |

Pure Python + ANSI. No deps. Inspired by Super Punch-Out!! + Rocky.

**Go the distance.** 🥊
