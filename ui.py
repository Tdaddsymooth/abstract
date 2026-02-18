"""
ui.py - Terminal UI helpers: colors, prompts, display formatting
"""
import os
import sys
import time


# ── ANSI color codes ──────────────────────────────────────────────────────────
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"

BLACK   = "\033[30m"
RED     = "\033[31m"
GREEN   = "\033[32m"
YELLOW  = "\033[33m"
BLUE    = "\033[34m"
MAGENTA = "\033[35m"
CYAN    = "\033[36m"
WHITE   = "\033[37m"

BRIGHT_RED     = "\033[91m"
BRIGHT_GREEN   = "\033[92m"
BRIGHT_YELLOW  = "\033[93m"
BRIGHT_BLUE    = "\033[94m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_CYAN    = "\033[96m"
BRIGHT_WHITE   = "\033[97m"

BG_RED    = "\033[41m"
BG_GREEN  = "\033[42m"
BG_YELLOW = "\033[43m"
BG_BLUE   = "\033[44m"


def clr():
    """Clear the terminal screen."""
    os.system("clear" if os.name != "nt" else "cls")


def pause(msg: str = "  Press ENTER to continue..."):
    input(f"\n{DIM}{msg}{RESET}")


def separator(char: str = "─", width: int = 70, color: str = DIM) -> str:
    return f"{color}{char * width}{RESET}"


def header(title: str, subtitle: str = "", color: str = BRIGHT_YELLOW):
    width = 70
    bar = "═" * width
    print(f"\n{color}{BOLD}{bar}{RESET}")
    print(f"{color}{BOLD}  {title.upper()}{RESET}")
    if subtitle:
        print(f"{DIM}  {subtitle}{RESET}")
    print(f"{color}{BOLD}{bar}{RESET}\n")


def section(title: str, color: str = CYAN):
    print(f"\n{color}{BOLD}▶ {title}{RESET}")
    print(separator())


def tag(text: str, color: str = WHITE, bg: str = "") -> str:
    return f"{bg}{color}{BOLD} {text} {RESET}"


def c(text: str, color: str) -> str:
    """Wrap text in a color code."""
    return f"{color}{text}{RESET}"


def money(amount: float) -> str:
    sign = "+" if amount >= 0 else ""
    col = BRIGHT_GREEN if amount >= 0 else BRIGHT_RED
    return f"{col}{sign}${amount:,.0f}{RESET}"


def stars(rating: float) -> str:
    """Return star rating display: ★★★½☆"""
    full = int(rating)
    half = 1 if (rating - full) >= 0.5 else 0
    empty = 5 - full - half
    s = f"{BRIGHT_YELLOW}{'★' * full}{'½' * half}{'☆' * empty}{RESET}"
    return s


def heat_color(heat: str) -> str:
    colors = {
        "dead":    DIM + "dead",
        "warm":    YELLOW + "warm",
        "hot":     BRIGHT_YELLOW + "HOT",
        "nuclear": BRIGHT_RED + BOLD + "NUCLEAR",
    }
    return colors.get(heat, heat) + RESET


def alignment_tag(alignment: str) -> str:
    if alignment == "face":
        return f"{BRIGHT_BLUE}[FACE]{RESET}"
    elif alignment == "heel":
        return f"{BRIGHT_RED}[HEEL]{RESET}"
    else:
        return f"{BRIGHT_MAGENTA}[TWEENER]{RESET}"


def stat_bar(value: int, width: int = 20) -> str:
    filled = int((value / 100) * width)
    if value >= 80:
        col = BRIGHT_GREEN
    elif value >= 60:
        col = BRIGHT_YELLOW
    elif value >= 40:
        col = YELLOW
    else:
        col = BRIGHT_RED
    bar = "█" * filled + "░" * (width - filled)
    return f"{col}{bar}{RESET} {BOLD}{value:3d}{RESET}"


def popularity_bar(value: int) -> str:
    return stat_bar(value, 15)


def morale_indicator(value: int) -> str:
    if value >= 80:
        return f"{BRIGHT_GREEN}● Excellent{RESET}"
    elif value >= 60:
        return f"{GREEN}● Good{RESET}"
    elif value >= 40:
        return f"{YELLOW}● Okay{RESET}"
    elif value >= 20:
        return f"{BRIGHT_RED}● Low{RESET}"
    else:
        return f"{RED}{BOLD}● MISERABLE{RESET}"


def reputation_tier(rep: int) -> str:
    if rep < 20:
        return f"{DIM}Local Indie{RESET}"
    elif rep < 35:
        return f"{WHITE}Regional{RESET}"
    elif rep < 50:
        return f"{YELLOW}Established{RESET}"
    elif rep < 65:
        return f"{BRIGHT_YELLOW}National{RESET}"
    elif rep < 80:
        return f"{CYAN}Major{RESET}"
    elif rep < 90:
        return f"{BRIGHT_CYAN}Top Promotion{RESET}"
    else:
        return f"{BRIGHT_YELLOW}{BOLD}WORLD LEADER{RESET}"


def wrestler_card(w, title_name: str = "") -> None:
    """Print a detailed wrestler card."""
    inj = f" {RED}[INJURED – {w.injury_weeks_remaining}wk]{RESET}" if w.injured else ""
    champ = f" {BRIGHT_YELLOW}[{title_name}]{RESET}" if title_name else ""
    print(f"\n  {BOLD}{BRIGHT_WHITE}{w.display_name}{RESET}{inj}{champ}")
    print(f"  {alignment_tag(w.alignment)}  {DIM}{STYLES.get(w.style, w.style)}{RESET}" if True else "")
    print(f"  {DIM}Style:{RESET} {CYAN}{w.style.title()}{RESET}  "
          f"{DIM}Pop:{RESET} {popularity_bar(w.popularity)}  "
          f"{DIM}Morale:{RESET} {morale_indicator(w.morale)}")
    print(f"  {DIM}Overall:{RESET} {BOLD}{w.overall:3d}{RESET}  "
          f"{DIM}W/L:{RESET} {BRIGHT_GREEN}{w.wins}{RESET}/{BRIGHT_RED}{w.losses}{RESET}  "
          f"{DIM}Salary/show:{RESET} {BRIGHT_YELLOW}${w.salary:,}{RESET}")
    for stat, val in w.stats.items():
        label = stat.replace("_", " ").title()
        print(f"    {DIM}{label:<12}{RESET} {stat_bar(val)}")
    if w.personality_traits:
        traits = ", ".join(w.personality_traits)
        print(f"  {DIM}Traits:{RESET} {MAGENTA}{traits}{RESET}")
    if w.finisher_name:
        print(f"  {DIM}Finisher:{RESET} {BOLD}{w.finisher_name}{RESET}")
    if w.catchphrase:
        print(f"  {DIM}Catchphrase:{RESET} \"{CYAN}{w.catchphrase}{RESET}\"")
    if w.gimmick:
        print(f"  {DIM}Gimmick:{RESET} {w.gimmick}")
    print()


# ── Input helpers ─────────────────────────────────────────────────────────────

def prompt_string(prompt: str, allow_empty: bool = False, default: str = "") -> str:
    suffix = f" [{default}]" if default else (" (optional)" if allow_empty else "")
    while True:
        val = input(f"  {CYAN}?{RESET} {prompt}{suffix}: ").strip()
        if not val and default:
            return default
        if not val and allow_empty:
            return ""
        if val:
            return val
        print(f"  {RED}Please enter a value.{RESET}")


def prompt_choice(prompt: str, options: list, descriptions: list = None,
                  allow_back: bool = False) -> int:
    """
    Display a numbered menu. Returns 0-based index of chosen option.
    If allow_back, option 0 means 'go back' (returns -1).
    """
    print(f"\n  {CYAN}{prompt}{RESET}")
    offset = 1 if allow_back else 1
    if allow_back:
        print(f"  {DIM}  0. ← Back{RESET}")
    for i, opt in enumerate(options, 1):
        desc = f"  {DIM}– {descriptions[i-1]}{RESET}" if descriptions and i <= len(descriptions) else ""
        print(f"  {BRIGHT_WHITE}{i:2d}.{RESET} {opt}{desc}")
    while True:
        raw = input(f"\n  {CYAN}>{RESET} ").strip()
        if allow_back and raw == "0":
            return -1
        try:
            idx = int(raw)
            if 1 <= idx <= len(options):
                return idx - 1
        except ValueError:
            pass
        print(f"  {RED}Enter a number between {'0' if allow_back else '1'} and {len(options)}.{RESET}")


def prompt_multi_choice(prompt: str, options: list, min_picks: int = 0,
                        max_picks: int = 99) -> list:
    """
    Let user pick multiple items. Returns list of 0-based indices.
    """
    print(f"\n  {CYAN}{prompt}{RESET}")
    if max_picks < 99:
        print(f"  {DIM}(pick {min_picks}–{max_picks}, comma-separated, e.g. 1,3){RESET}")
    else:
        print(f"  {DIM}(comma-separated numbers, or leave blank for none){RESET}")
    for i, opt in enumerate(options, 1):
        print(f"  {BRIGHT_WHITE}{i:2d}.{RESET} {opt}")
    while True:
        raw = input(f"\n  {CYAN}>{RESET} ").strip()
        if not raw and min_picks == 0:
            return []
        try:
            picks = [int(x.strip()) - 1 for x in raw.split(",") if x.strip()]
            if all(0 <= p < len(options) for p in picks):
                if min_picks <= len(picks) <= max_picks:
                    return picks
                print(f"  {RED}Pick between {min_picks} and {max_picks} items.{RESET}")
            else:
                print(f"  {RED}Numbers must be 1–{len(options)}.{RESET}")
        except ValueError:
            print(f"  {RED}Use comma-separated numbers.{RESET}")


def prompt_int(prompt: str, lo: int = 0, hi: int = 9999,
               default: int = None) -> int:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"  {CYAN}?{RESET} {prompt} ({lo}–{hi}){suffix}: ").strip()
        if not raw and default is not None:
            return default
        try:
            val = int(raw)
            if lo <= val <= hi:
                return val
        except ValueError:
            pass
        print(f"  {RED}Enter a number between {lo} and {hi}.{RESET}")


def prompt_yes_no(prompt: str, default: bool = True) -> bool:
    yn = "Y/n" if default else "y/N"
    while True:
        raw = input(f"  {CYAN}?{RESET} {prompt} [{yn}]: ").strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print(f"  {RED}Type y or n.{RESET}")


def typewriter(text: str, delay: float = 0.018, color: str = ""):
    """Print text character by character for drama."""
    for ch in text:
        sys.stdout.write(color + ch + RESET if color else ch)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def drama_pause(seconds: float = 0.8):
    time.sleep(seconds)


def announce(text: str):
    """Big announcement style print."""
    print(f"\n  {BRIGHT_YELLOW}{BOLD}» {text}{RESET}")
    drama_pause(0.4)


def narrative_line(text: str, indent: int = 4):
    print(f"{' ' * indent}{WHITE}{text}{RESET}")
    drama_pause(0.05)


def match_rating_display(rating: float):
    print(f"\n  {BOLD}Match Rating:{RESET} {stars(rating)}  {BRIGHT_WHITE}({rating:.2f}/5.00){RESET}")


# Import here to avoid circular dependency
try:
    from models import STYLES
except ImportError:
    STYLES = {}
