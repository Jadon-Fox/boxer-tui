#!/usr/bin/env python3
"""
BoxerTUI v2 — SNES Super Punch-Out!! inspired TUI for training orchestrators
Dense pixel-art style ASCII (chunky gloves, exaggerated faces, ring ropes, stars).
Metaphor: Model = scrappy Little Mac style fighter | LOSS = big boss opponent.

  Loading: warm-up shadowboxing / Rocky jump with big gloves
  Training: first-person-ish arena feel with two big boxers
  Good grads: star punches, uppercuts, opponent reels with stars
  Bad grads: you take hits, stars around head, cover-up
  Finish: KO with stars or victory pose

Usage:
    from boxer_tui import BoxerArena
    arena = BoxerArena()
    arena.loading()
    arena.train_step(loss=0.4)
    arena.finish(won=True)
"""

from __future__ import annotations
import sys
import time
from typing import List, Optional

# ---------------------------------------------------------------------------
# ANSI
# ---------------------------------------------------------------------------
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BG_DARK = "\033[40m"

def clear():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

# ---------------------------------------------------------------------------
# SNES Punch-Out style frames (dense, chunky, expressive)
# ---------------------------------------------------------------------------

LOADING_FRAMES: List[str] = [
# 0 crouch / ready
r"""
   ╔════════════════════════════════════════════════════════╗
   ║          ★  G R A D I E N T   B O X E R  ★             ║
   ╚════════════════════════════════════════════════════════╝
              .------.              
             /  o  o  \             
            |   --    |   ╭─────╮   
             \  __  /    │ GREEN│   
              |    |     │GLOVES│   
             /|    |\     ╰─────╯   
            / |    | \              
           d  |    |  b             
          =================         
        \"Let's go the distance!\"    
""",
# 1 bounce up
r"""
   ╔════════════════════════════════════════════════════════╗
   ║          ★  G R A D I E N T   B O X E R  ★             ║
   ╚════════════════════════════════════════════════════════╝
               .------.             
              /  ^  ^  \            
             |   --    |            
              \  __  /              
               |    |     ╭───╮     
              /|    |\    │ ✊ │     
             / |    | \   ╰───╯     
            d  |    |  b            
           =================        
         \"Adriannnn!!\"              
""",
# 2 peak jump + fist high (star punch feel)
r"""
   ╔════════════════════════════════════════════════════════╗
   ║          ★  G R A D I E N T   B O X E R  ★             ║
   ╚════════════════════════════════════════════════════════╝
         ★          .------.        ★   
        ╱ ╲        /  o  o  \      ╱ ╲  
                   |   --    |          
                    \  __  /            
                     |    |             
                    /|    |\            
                   / |    | \           
                  d  |    |  b          
                 =================      
            \"Eye of the Tiger!!\"        
""",
# 3 land + pump
r"""
   ╔════════════════════════════════════════════════════════╗
   ║          ★  G R A D I E N T   B O X E R  ★             ║
   ╚════════════════════════════════════════════════════════╝
              .------.      ╭───╮   
             /  >  <  \     │ ✊ │   
            |   --    |     ╰───╯   
             \  __  /               
              |    |                
             /|    |\               
            / |    | \              
           d  |    |  b             
          =================         
        \"Gonna fly now!!\"           
""",
]

ARENA_HEADER = r"""
   ╔════════════════════════════════════════════════════════════╗
   ║  ★ SUPER TRAINING RING ★  MODEL vs LOSS  ★ SNES STYLE ★   ║
   ╚════════════════════════════════════════════════════════════╝
"""

# Good frames – you land clean shots, opponent takes stars
GOOD_FRAMES: List[str] = [
# jab / star punch
r"""
     YOU (MODEL) ★★★                    LOSS (BOSS)
        .------.                           .------.
       /  o  o  \                         /  x  x  \  ★
      |   --    |  ╭───╮                 |   --    |
       \  __  /   │ ✊ │                  \  __  / 
        |    |    ╰───╯                   |    |
       /|    |\                          /|    |\
      / |    | \                        / |    | \
     d  |    |  b                      d  |    |  b
    =================                 =================
    HP [██████████] 100               HP [██████░░░░] 60
     \"STAR PUNCH!!\"                     \"OOF!!\"
   ────────────────────────────────────────────────────
   Loss ↓  Gradients clean  •  DOMINATING the ring
""",
# uppercut (polished from user feedback)
r"""
     YOU (MODEL) ★★★                    LOSS (BOSS)
        .------.                           .------.
       /  ^  ^  \                         /  @  @  \  ★★
      |   --    |  ╭───╮                 |   --    |
       \  __  /   │ ✊ │                  \  __  / 
        |    |    ╰───╯                   |    |
       /|    |\                          /|    |\
      / |    | \                        / |    | \
     d  |    |  b                      d  |    |  b
    =================                 =================
    HP [█████████░] 94                HP [████████░░] 82
     \"UPPERCUT!!\"                       \"UGGH...\"
   ────────────────────────────────────────────────────
   Loss ↓  Gradients clean  •  DOMINATING the ring
""",
# body blow / clean combo
r"""
     YOU (MODEL) ★★★                    LOSS (BOSS)
        .------.                           .------.
       /  o  o  \                         /  x  x  \
      |   --    |  ╭───╮                 |   --    |  ★
       \  __  /   │ 👊 │                  \  __  / 
        |    |    ╰───╯                   |    |
       /|    |\                          /|    |\
      / |    | \                        / |    | \
     d  |    |  b                      d  |    |  b
    =================                 =================
    HP [██████████] 100               HP [███░░░░░░░] 30
     \"BODY BLOW!!\"                      \"...\"
   ────────────────────────────────────────────────────
   Loss ↓  Gradients aligned  •  Star power rising
""",
]

# Bad frames – you get rocked, stars around head, cover up
BAD_FRAMES: List[str] = [
# take a big hit
r"""
     YOU (MODEL)                        LOSS (BOSS) ★★★
        .------.  ★                        .------.
       /  *  *  \                         /  >  <  \
      |   --    |                         |   --    |  ╭───╮
       \  __  /                           \  __  /   │ ✊ │
        |    |                             |    |    ╰───╯
       /|    |\                           /|    |\
      / |    | \                         / |    | \
     d  |    |  b                       d  |    |  b
    =================                  =================
    HP [██████░░░░] 60                 HP [██████████] 100
     \"OOF!!\"                             \"GOTCHA!!\"
   ────────────────────────────────────────────────────
   Loss ↑  Gradients exploding  •  ON THE ROPES
""",
# dizzy / stars
r"""
     YOU (MODEL) ★ ★ ★                  LOSS (BOSS)
        .------.                           .------.
       /  @  @  \                         /  o  o  \
      |   --    |                         |   --    |
       \  __  /                           \  __  / 
        |    |                             |    |
       /|    |\                           /|    |\
      / |    | \                         / |    | \
     d  |    |  b                       d  |    |  b
    =================                  =================
    HP [████░░░░░░] 40                 HP [██████████] 100
     \"I'm seeing stars...\"               \"Heh heh...\"
   ────────────────────────────────────────────────────
   Loss ↑  Bad batch  •  Recover next step
""",
# cover up / duck
r"""
     YOU (MODEL)                        LOSS (BOSS) ★
        .------.                           .------.
       /  >  <  \                         /  o  o  \  ╭───╮
      |   --    |                         |   --    |  │ 👊 │
       \  __  /                           \  __  /   ╰───╯
        |    |                             |    |
       /|    |\                           /|    |\
      / |    | \                         / |    | \
     d  |    |  b                       d  |    |  b
    =================                  =================
    HP [███░░░░░░░] 30                 HP [██████████] 100
     \"COVER UP!!\"                        \"PRESSING!!\"
   ────────────────────────────────────────────────────
   Loss ↑  Protect the weights  •  Survive the round
""",
]

VICTORY = r"""
   ╔════════════════════════════════════════════════════════════╗
   ║           ★★★  K N O C K O U T ! ! !  ★★★                 ║
   ╚════════════════════════════════════════════════════════════╝

     YOU (MODEL) ★★★★★                 LOSS (BOSS)
        .------.                           .------.
       /  ^  ^  \                         /  x  x  \
      |   --    |  ╭───╮                 |   --    |
       \  __  /   │ 🏆 │                  \  __  / 
        |    |    ╰───╯                   |    |
       /|    |\                          /|    |\
      / |    | \                        / |    | \
     d  |    |  b                      d  |    |  b
    =================                 =================
    HP [██████████] 100               HP [░░░░░░░░░░] 0
     \"STILL STANDING!!\"                  \".....\"
   ────────────────────────────────────────────────────
   Training complete. Model wins the belt.
   Weights saved. You went the distance like Little Mac.
"""

DEFEAT = r"""
   ╔════════════════════════════════════════════════════════════╗
   ║           ✗✗✗  Y O U   G O T   K O ' d  ✗✗✗               ║
   ╚════════════════════════════════════════════════════════════╝

     YOU (MODEL)                        LOSS (BOSS) ★★★★★
        .------.                           .------.
       /  x  x  \                         /  ^  ^  \
      |   --    |                         |   --    |  ╭───╮
       \  __  /                           \  __  /   │ 🏆 │
        |    |                             |    |    ╰───╯
       /|    |\                           /|    |\
      / |    | \                         / |    | \
     d  |    |  b                       d  |    |  b
    =================                  =================
    HP [░░░░░░░░░░] 0                  HP [██████████] 100
     \"...\"                               \"Too easy.\"
   ────────────────────────────────────────────────────
   Training finished poorly. Check lr, data, or clipping.
   Rematch? Doc Louis would say \"get back up, champ!\"
"""

IDLE = r"""
     YOU (MODEL)                        LOSS (BOSS)
        .------.                           .------.
       /  o  o  \                         /  o  o  \
      |   --    |                         |   --    |
       \  __  /                           \  __  / 
        |    |                             |    |
       /|    |\                           /|    |\
      / |    | \                         / |    | \
     d  |    |  b                       d  |    |  b
    =================                  =================
    HP [██████████] 100                HP [██████████] 100
     \"Ready\"                             \"Ready\"
   ────────────────────────────────────────────────────
   Waiting for next step...
"""

# ---------------------------------------------------------------------------
# Class
# ---------------------------------------------------------------------------
class BoxerArena:
    """SNES Punch-Out style TUI visualizer for training loops."""

    def __init__(self, speed: float = 0.18, use_color: bool = True):
        self.speed = speed
        self.use_color = use_color and sys.stdout.isatty()
        self._prev_loss: Optional[float] = None
        self._step = 0
        self._good_streak = 0
        self._bad_streak = 0

    def _c(self, text: str, color: str) -> str:
        if not self.use_color:
            return text
        return f"{color}{text}{C.RESET}"

    def _render(self, frame: str, extra: str = ""):
        clear()
        print(self._c(ARENA_HEADER, C.CYAN + C.BOLD))
        print(frame)
        if extra:
            print(extra)
        sys.stdout.flush()

    def loading(self, duration: float = 3.0, message: str = "Loading model & CUDA kernels..."):
        """Punch-Out style warm-up jump + fist pump."""
        hide_cursor()
        try:
            end = time.time() + duration
            i = 0
            while time.time() < end:
                clear()
                frame = LOADING_FRAMES[i % len(LOADING_FRAMES)]
                print(self._c(frame, C.YELLOW + C.BOLD))
                print(self._c(f"   {message}", C.CYAN))
                print(self._c(f"   step {i+1}  •  warming up the ring ...", C.DIM))
                sys.stdout.flush()
                time.sleep(self.speed * 1.1)
                i += 1
        finally:
            show_cursor()

    def train_step(self, loss: float, lr: Optional[float] = None,
                   epoch: Optional[int] = None, step: Optional[int] = None):
        self._step += 1
        good = True
        if self._prev_loss is not None:
            good = loss <= self._prev_loss * 1.02
            if good:
                self._good_streak += 1
                self._bad_streak = 0
            else:
                self._bad_streak += 1
                self._good_streak = 0
        self._prev_loss = loss

        if good:
            frames = GOOD_FRAMES
            color = C.GREEN
            status = "DOMINATING ★★★"
        else:
            frames = BAD_FRAMES
            color = C.RED
            status = "ON THE ROPES"

        frame = frames[self._step % len(frames)]
        extra = f"   Loss: {loss:.4f}"
        if lr is not None:
            extra += f"   lr: {lr:.2e}"
        if epoch is not None:
            extra += f"   epoch: {epoch}"
        if step is not None:
            extra += f"   step: {step}"
        extra += f"\n   Streak: {self._good_streak} good / {self._bad_streak} bad   [{status}]"

        hide_cursor()
        try:
            self._render(self._c(frame, color), extra)
            time.sleep(self.speed * 0.6)
        finally:
            show_cursor()

    def idle(self):
        self._render(IDLE)

    def finish(self, won: Optional[bool] = None, final_loss: Optional[float] = None,
               message: str = ""):
        if won is None:
            won = self._good_streak >= self._bad_streak

        hide_cursor()
        try:
            if won:
                print(self._c(VICTORY, C.GREEN + C.BOLD))
            else:
                print(self._c(DEFEAT, C.RED + C.BOLD))
            if final_loss is not None:
                print(f"   Final loss: {final_loss:.4f}")
            if message:
                print(f"   {message}")
            print()
            sys.stdout.flush()
            time.sleep(1.8)
        finally:
            show_cursor()

    def banner(self, title: str = "YOUR TRAINING ORCHESTRATOR"):
        clear()
        art = f"""
{C.BOLD}{C.CYAN}
   ██████╗  ██████╗ ██╗  ██╗███████╗██████╗ 
   ██╔══██╗██╔═══██╗╚██╗██╔╝██╔════╝██╔══██╗
   ██████╔╝██║   ██║ ╚███╔╝ █████╗  ██████╔╝
   ██╔══██╗██║   ██║ ██╔██╗ ██╔══╝  ██╔══██╗
   ██████╔╝╚██████╔╝██╔╝ ██╗███████╗██║  ██║
   ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{C.RESET}
          {C.YELLOW}{C.BOLD}{title}{C.RESET}
          {C.DIM}SNES Super Punch-Out style  •  Model vs Loss{C.RESET}
          {C.MAGENTA}🥊  Custom CUDA kernels ready  🥊{C.RESET}
"""
        print(art)
        time.sleep(1.2)


def demo(fast: bool = False):
    speed = 0.08 if fast else 0.20
    arena = BoxerArena(speed=speed)
    arena.banner("GRADIENT BOXER v2  •  SNES STYLE")
    arena.loading(duration=1.8 if fast else 3.0,
                  message="Loading model + custom CUDA kernels...")

    losses = [1.2, 1.05, 0.92, 0.88, 0.95, 1.1, 0.85, 0.72, 0.68, 0.55, 0.61, 0.48, 0.41]
    for i, loss in enumerate(losses):
        arena.train_step(loss=loss, lr=2e-4, epoch=1, step=i+1)
        time.sleep(0.05 if fast else 0.12)

    arena.finish(won=True, final_loss=0.41,
                 message="Nice run. Model ready for inference. Doc Louis is proud.")

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Gradient Boxer TUI v2 — SNES Punch-Out style")
    p.add_argument("--fast", action="store_true", help="snappy demo")
    args = p.parse_args()
    try:
        demo(fast=args.fast)
    except KeyboardInterrupt:
        show_cursor()
        print("\nInterrupted.")
    finally:
        show_cursor()
