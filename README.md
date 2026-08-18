# Boxer TUI / Gradient Boxer (SNES Super Punch-Out style)

**v2** — Completely upgraded to old-school SNES boxing game aesthetics (Super Punch-Out!! inspired).

Dense, chunky, expressive ASCII with:
- Big pixel-art style faces and gloves
- Ring ropes + HP bars
- Star punches / stars around head for hits
- Little-Mac-style scrappy Model vs big boss LOSS
- Classic warm-up jumps and KO screens

## Quick start

```bash
python3 boxer_tui.py
python3 boxer_tui.py --fast
```

## Integrate

```python
from boxer_tui import BoxerArena

arena = BoxerArena(speed=0.15)
arena.banner("My Orchestrator")
arena.loading(duration=3.0, message="Loading model + CUDA kernels...")

# in training loop
arena.train_step(loss=loss.item(), lr=lr, epoch=epoch, step=step)

arena.finish(won=True, final_loss=final_loss)
```

## Metaphor

| Signal                  | Visual                          | Feel                  |
|-------------------------|---------------------------------|-----------------------|
| Loss falling            | Star punch / uppercut           | DOMINATING ★★★        |
| Loss rising             | Stars around head / cover-up    | ON THE ROPES          |
| Good run end            | KO + trophy                     | ★★★ KNOCKOUT!!!       |
| Bad run end             | You KO'd                        | ✗✗✗ YOU GOT KO'd      |

Inspired by Super Punch-Out!! (SNES) + Rocky warm-up energy.
No Unsloth animal. Pure boxing.

Go the distance, champ. 🥊
