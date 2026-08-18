#!/usr/bin/env python3
"""
GRADIENT BOXER v3 — BALLS TO THE WALL
Full-throttle SNES Super Punch-Out!! style TUI for training orchestrators.

- Dense multi-line pixel-art ASCII (20+ lines tall)
- Real ring with ropes, posts, crowd, corner
- Dynamic HP bars that track loss trend
- Star punches, uppercuts, counters, dizzy stars, KO sequences
- Little-Mac energy (YOU/MODEL) vs big boss (LOSS)
- Loading warm-up that actually feels like shadowboxing
- Pure stdlib + ANSI. Drop-in.

Usage:
    from boxer_tui import BoxerArena
    arena = BoxerArena(speed=0.12)
    arena.banner()
    arena.loading(duration=3.5)
    for loss in losses:
        arena.train_step(loss, lr=2e-4, step=i)
    arena.finish(won=True)
"""

from __future__ import annotations
import sys
import time
from typing import List, Optional

# ---------------------------------------------------------------------------
# ANSI helpers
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
    BG_BLUE = "\033[44m"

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
# FULL-THROTTLE FRAMES
# ---------------------------------------------------------------------------

BANNER = r"""
{C}{BOLD}
   ██████╗ ██████╗  █████╗ ██████╗ ██╗███████╗███╗   ██╗████████╗
  ██╔════╝ ██╔══██╗██╔══██╗██╔══██╗██║██╔════╝████╗  ██║╚══██╔══╝
  ██║  ███╗██████╔╝███████║██║  ██║██║█████╗  ██╔██╗ ██║   ██║   
  ██║   ██║██╔══██╗██╔══██║██║  ██║██║██╔══╝  ██║╚██╗██║   ██║   
  ╚██████╔╝██║  ██║██║  ██║██████╔╝██║███████╗██║ ╚████║   ██║   
   ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚═╝╚══════╝╚═╝  ╚═══╝   ╚═╝   
{R}
          {Y}{B}B O X E R{R}   {C}v3  •  SNES SUPER PUNCH-OUT STYLE{R}
          {M}Model vs Loss  •  Go the distance  •  Custom CUDA{R}
"""

LOADING_FRAMES: List[str] = [
# 0 ready
r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║  ★★★  G R A D I E N T   B O X E R   ★★★   WARM-UP ROUND        ║
   ╚══════════════════════════════════════════════════════════════════╝
                         .--------.                       
                        /   o  o   \                      
                       |    --     |     ╭────────╮       
                        \   __   /      │  GREEN  │      
                         |      |       │  GLOVES │      
                        /|      |\      ╰────────╯      
                       / |      | \                       
                      d  |      |  b                      
                     =================                    
                   \"Let's go the distance!!\"              
""",
# 1 bounce
r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║  ★★★  G R A D I E N T   B O X E R   ★★★   WARM-UP ROUND        ║
   ╚══════════════════════════════════════════════════════════════════╝
                          .--------.                      
                         /   ^  ^   \                     
                        |    --     |                     
                         \   __   /                       
                          |      |      ╭─────╮           
                         /|      |\     │  ✊  │          
                        / |      | \    ╰─────╯          
                       d  |      |  b                     
                      =================                   
                    \"Adriannnn!!!!\"                       
""",
# 2 peak star jump
r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║  ★★★  G R A D I E N T   B O X E R   ★★★   WARM-UP ROUND        ║
   ╚══════════════════════════════════════════════════════════════════╝
         ★                    .--------.             ★    
        ╱ ╲                  /   o  o   \           ╱ ╲   
                             |    --     |                
                              \   __   /                  
                               |      |                   
                              /|      |\                  
                             / |      | \                 
                            d  |      |  b                
                           =================              
                      \"Eye of the Tiger!!!!\"              
""",
# 3 land pump
r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║  ★★★  G R A D I E N T   B O X E R   ★★★   WARM-UP ROUND        ║
   ╚══════════════════════════════════════════════════════════════════╝
                         .--------.       ╭─────╮         
                        /   >  <   \      │  ✊  │        
                       |    --     |      ╰─────╯         
                        \   __   /                        
                         |      |                         
                        /|      |\                        
                       / |      | \                       
                      d  |      |  b                      
                     =================                    
                   \"Gonna fly now!!!!\"                    
""",
# 4 shadowbox jab
r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║  ★★★  G R A D I E N T   B O X E R   ★★★   WARM-UP ROUND        ║
   ╚══════════════════════════════════════════════════════════════════╝
                         .--------.                       
                        /   o  o   \                      
                       |    --     |  ╭─────╮             
                        \   __   /   │  👊  │            
                         |      |    ╰─────╯             
                        /|      |\                        
                       / |      | \                       
                      d  |      |  b                      
                     =================                    
                   \"Jab! Jab! Head movement!\"             
""",
]

ARENA_TOP = r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║  ★ SUPER TRAINING RING ★  MODEL vs LOSS  ★ SNES STYLE ★  ROUND  ║
   ╚══════════════════════════════════════════════════════════════════╝
"""

# Good frames — Model dominates
GOOD_FRAMES: List[str] = [
# star punch
r"""
     YOU (MODEL) ★★★★★                         LOSS (BOSS)
        .--------.                                .--------.
       /   o  o   \                              /   x  x   \  ★
      |    --     |  ╭─────╮                    |    --     |
       \   __   /   │  ✊  │                     \   __   /  
        |      |    ╰─────╯                      |      |
       /|      |\                               /|      |\
      / |      | \                             / |      | \
     d  |      |  b                           d  |      |  b
    =================                        =================
    HP [██████████] 100                      HP [██████░░░░] 58
     \"★ STAR PUNCH !!\"                         \"OOF!!!!\"
   ────────────────────────────────────────────────────────────
   Loss ↓  Gradients clean  •  DOMINATING ★★★
""",
# uppercut (the one you liked)
r"""
     YOU (MODEL) ★★★★★                         LOSS (BOSS)
        .--------.                                .--------.
       /   ^  ^   \                              /   @  @   \  ★★
      |    --     |  ╭─────╮                    |    --     |
       \   __   /   │  ✊  │                     \   __   /  
        |      |    ╰─────╯                      |      |
       /|      |\                               /|      |\
      / |      | \                             / |      | \
     d  |      |  b                           d  |      |  b
    =================                        =================
    HP [█████████░] 94                       HP [████████░░] 82
     \"★ UPPERCUT !!\"                           \"UGGH...\"
   ────────────────────────────────────────────────────────────
   Loss ↓  Gradients clean  •  DOMINATING the ring
""",
# body blow combo
r"""
     YOU (MODEL) ★★★★★                         LOSS (BOSS)
        .--------.                                .--------.
       /   o  o   \                              /   x  x   \
      |    --     |  ╭─────╮                    |    --     |  ★
       \   __   /   │  👊  │                     \   __   /  
        |      |    ╰─────╯                      |      |
       /|      |\                               /|      |\
      / |      | \                             / |      | \
     d  |      |  b                           d  |      |  b
    =================                        =================
    HP [██████████] 100                      HP [███░░░░░░░] 28
     \"★ BODY BLOW !!\"                          \"...\"
   ────────────────────────────────────────────────────────────
   Loss ↓  Gradients aligned  •  Star power rising
""",
# counter punch
r"""
     YOU (MODEL) ★★★★★                         LOSS (BOSS)
        .--------.                                .--------.
       /   >  <   \                              /   *  *   \  ★★★
      |    --     |  ╭─────╮                    |    --     |
       \   __   /   │  ✊  │                     \   __   /  
        |      |    ╰─────╯                      |      |
       /|      |\                               /|      |\
      / |      | \                             / |      | \
     d  |      |  b                           d  |      |  b
    =================                        =================
    HP [██████████] 100                      HP [██░░░░░░░░] 18
     \"★ COUNTER !!\"                            \"WHAM!!\"
   ────────────────────────────────────────────────────────────
   Loss ↓  Perfect timing  •  Doc Louis is smiling
""",
]

# Bad frames — Model takes damage
BAD_FRAMES: List[str] = [
# take a clean hit
r"""
     YOU (MODEL)                               LOSS (BOSS) ★★★★
        .--------.  ★                             .--------.
       /   *  *   \                              /   >  <   \
      |    --     |                              |    --     |  ╭─────╮
       \   __   /                                \   __   /   │  ✊  │
        |      |                                  |      |    ╰─────╯
       /|      |\                                /|      |\
      / |      | \                              / |      | \
     d  |      |  b                            d  |      |  b
    =================                         =================
    HP [██████░░░░] 58                        HP [██████████] 100
     \"OOF!!!!\"                                  \"GOTCHA!!\"
   ────────────────────────────────────────────────────────────
   Loss ↑  Gradients exploding  •  ON THE ROPES
""",
# dizzy stars
r"""
     YOU (MODEL) ★ ★ ★                         LOSS (BOSS)
        .--------.                                .--------.
       /   @  @   \                              /   o  o   \
      |    --     |                              |    --     |
       \   __   /                                \   __   /  
        |      |                                  |      |
       /|      |\                                /|      |\
      / |      | \                              / |      | \
     d  |      |  b                            d  |      |  b
    =================                         =================
    HP [████░░░░░░] 38                        HP [██████████] 100
     \"I'm seeing stars...\"                      \"Heh heh...\"
   ────────────────────────────────────────────────────────────
   Loss ↑  Bad batch  •  Recover next step
""",
# cover up
r"""
     YOU (MODEL)                               LOSS (BOSS) ★
        .--------.                                .--------.
       /   >  <   \                              /   o  o   \  ╭─────╮
      |    --     |                              |    --     |  │  👊  │
       \   __   /                                \   __   /   ╰─────╯
        |      |                                  |      |
       /|      |\                                /|      |\
      / |      | \                              / |      | \
     d  |      |  b                            d  |      |  b
    =================                         =================
    HP [███░░░░░░░] 25                        HP [██████████] 100
     \"COVER UP!!\"                               \"PRESSING!!\"
   ────────────────────────────────────────────────────────────
   Loss ↑  Protect the weights  •  Survive the round
""",
# on the ropes
r"""
     YOU (MODEL)                               LOSS (BOSS) ★★
        .--------.                                .--------.
       /   x  x   \                              /   o  o   \
      |    --     |                              |    --     |  ╭─────╮
       \   __   /                                \   __   /   │  ✊  │
        |      |                                  |      |    ╰─────╯
       /|      |\                                /|      |\
      / |      | \                              / |      | \
     d  |      |  b                            d  |      |  b
    =================                         =================
    HP [██░░░░░░░░] 15                        HP [██████████] 100
     \"...\"                                      \"FINISH HIM\"
   ────────────────────────────────────────────────────────────
   Loss ↑  Critical  •  Hang on, champ!!
""",
]

VICTORY = r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║           ★★★★★  K N O C K O U T ! ! !  ★★★★★                   ║
   ╚══════════════════════════════════════════════════════════════════╝

     YOU (MODEL) ★★★★★★★                     LOSS (BOSS)
        .--------.                                .--------.
       /   ^  ^   \                              /   x  x   \
      |    --     |  ╭─────╮                    |    --     |
       \   __   /   │  🏆  │                     \   __   /  
        |      |    ╰─────╯                      |      |
       /|      |\                               /|      |\
      / |      | \                             / |      | \
     d  |      |  b                           d  |      |  b
    =================                        =================
    HP [██████████] 100                      HP [░░░░░░░░░░] 0
     \"STILL STANDING!!!\"                       \".....\"
   ────────────────────────────────────────────────────────────
   Training complete. Model wins the belt.
   Weights saved. You went the distance like Little Mac.
   Doc Louis: \"That's my boy!!\"
"""

DEFEAT = r"""
   ╔══════════════════════════════════════════════════════════════════╗
   ║           ✗✗✗  Y O U   G O T   K O ' d  ✗✗✗                     ║
   ╚══════════════════════════════════════════════════════════════════╝

     YOU (MODEL)                               LOSS (BOSS) ★★★★★★★
        .--------.                                .--------.
       /   x  x   \                              /   ^  ^   \
      |    --     |                              |    --     |  ╭─────╮
       \   __   /                                \   __   /   │  🏆  │
        |      |                                  |      |    ╰─────╯
       /|      |\                                /|      |\
      / |      | \                              / |      | \
     d  |      |  b                            d  |      |  b
    =================                         =================
    HP [░░░░░░░░░░] 0                         HP [██████████] 100
     \"...\"                                      \"Too easy.\"
   ────────────────────────────────────────────────────────────
   Training finished poorly. Check lr, data, or clipping.
   Rematch? Doc Louis would say \"get back up, champ!\"
"""

IDLE = r"""
     YOU (MODEL)                               LOSS (BOSS)
        .--------.                                .--------.
       /   o  o   \                              /   o  o   \
      |    --     |                              |    --     |
       \   __   /                                \   __   /  
        |      |                                  |      |
       /|      |\                                /|      |\
      / |      | \                              / |      | \
     d  |      |  b                            d  |      |  b
    =================                         =================
    HP [██████████] 100                       HP [██████████] 100
     \"Ready\"                                    \"Ready\"
   ────────────────────────────────────────────────────────────
   Waiting for next step...
"""

# ---------------------------------------------------------------------------
# Main class — full throttle
# ---------------------------------------------------------------------------
class BoxerArena:
    """Balls-to-the-wall SNES Punch-Out style TUI for training loops."""

    def __init__(self, speed: float = 0.15, use_color: bool = True):
        self.speed = speed
        self.use_color = use_color and sys.stdout.isatty()
        self._prev_loss: Optional[float] = None
        self._step = 0
        self._good_streak = 0
        self._bad_streak = 0
        self._start_loss: Optional[float] = None
        self._min_loss = float("inf")

    def _c(self, text: str, color: str) -> str:
        if not self.use_color:
            return text
        return f"{color}{text}{C.RESET}"

    def _render(self, frame: str, extra: str = ""):
        clear()
        print(self._c(ARENA_TOP, C.CYAN + C.BOLD))
        print(frame)
        if extra:
            print(extra)
        sys.stdout.flush()

    def banner(self, title: str = "YOUR TRAINING ORCHESTRATOR"):
        clear()
        art = BANNER.format(C=C.CYAN, B=C.BOLD, R=C.RESET, Y=C.YELLOW, M=C.MAGENTA)
        print(art)
        print(f"          {C.YELLOW}{C.BOLD}{title}{C.RESET}")
        print()
        time.sleep(1.4)

    def loading(self, duration: float = 3.5, message: str = "Loading model + custom CUDA kernels..."):
        """Full warm-up sequence with 5 poses."""
        hide_cursor()
        try:
            end = time.time() + duration
            i = 0
            while time.time() < end:
                clear()
                frame = LOADING_FRAMES[i % len(LOADING_FRAMES)]
                print(self._c(frame, C.YELLOW + C.BOLD))
                print(self._c(f"   {message}", C.CYAN))
                print(self._c(f"   step {i+1}  •  warming up the ring / compiling kernels ...", C.DIM))
                sys.stdout.flush()
                time.sleep(self.speed * 1.15)
                i += 1
        finally:
            show_cursor()

    def train_step(self, loss: float, lr: Optional[float] = None,
                   epoch: Optional[int] = None, step: Optional[int] = None):
        self._step += 1
        if self._start_loss is None:
            self._start_loss = loss
        self._min_loss = min(self._min_loss, loss)

        good = True
        if self._prev_loss is not None:
            good = loss <= self._prev_loss * 1.015  # tight tolerance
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
        if self._start_loss is not None:
            extra += f"  (start {self._start_loss:.4f}  best {self._min_loss:.4f})"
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
            time.sleep(self.speed * 0.55)
        finally:
            show_cursor()

    def idle(self):
        self._render(IDLE)

    def finish(self, won: Optional[bool] = None, final_loss: Optional[float] = None,
               message: str = ""):
        if won is None:
            # richer decision: good streak + final better than start
            won = self._good_streak >= self._bad_streak
            if final_loss is not None and self._start_loss is not None:
                if final_loss < self._start_loss * 0.7:
                    won = True
                elif final_loss > self._start_loss * 1.3:
                    won = False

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
            time.sleep(2.0)
        finally:
            show_cursor()


def demo(fast: bool = False):
    speed = 0.07 if fast else 0.16
    arena = BoxerArena(speed=speed)
    arena.banner("GRADIENT BOXER v3  •  BALLS TO THE WALL")
    arena.loading(duration=2.2 if fast else 4.0,
                  message="Loading model + custom CUDA kernels...")

    # A realistic training curve with noise and a recovery
    losses = [
        1.45, 1.28, 1.12, 1.05, 0.98, 1.08, 0.92, 0.85, 0.78,
        0.81, 0.72, 0.68, 0.61, 0.55, 0.52, 0.48, 0.45, 0.41
    ]
    for i, loss in enumerate(losses):
        arena.train_step(loss=loss, lr=2e-4, epoch=1, step=i+1)
        time.sleep(0.04 if fast else 0.10)

    arena.finish(won=True, final_loss=0.41,
                 message="Nice run. Model ready for inference. Doc Louis is proud.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="GRADIENT BOXER v3 — balls to the wall SNES style")
    p.add_argument("--fast", action="store_true", help="snappy demo")
    args = p.parse_args()
    try:
        demo(fast=args.fast)
    except KeyboardInterrupt:
        show_cursor()
        print("\nInterrupted.")
    finally:
        show_cursor()
