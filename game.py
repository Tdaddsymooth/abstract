#!/usr/bin/env python3
"""
game.py - Pro Wrestling Promotion Manager
Main entry point and all interactive menus/wizards.
"""
import random
import sys

from models import (
    Wrestler, Title, Show, Promotion, STYLES, ALIGNMENTS,
    PERSONALITY_TRAITS, STIPULATIONS,
)
from ui import (
    clr, pause, separator, header, section, c, money, stars, heat_color,
    alignment_tag, stat_bar, popularity_bar, morale_indicator, reputation_tier,
    wrestler_card, prompt_string, prompt_choice, prompt_multi_choice,
    prompt_int, prompt_yes_no, typewriter, drama_pause, announce,
    narrative_line, match_rating_display,
    RESET, BOLD, DIM, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE,
    BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_BLUE, BRIGHT_MAGENTA,
    BRIGHT_CYAN, BRIGHT_WHITE, BG_RED, BG_GREEN,
)
from data import (
    GIMMICK_EXAMPLES, FINISHER_MOVES, CATCHPHRASES,
    get_available_venues, random_city, save_game, load_game, save_exists,
    delete_save,
)
from engine import (
    simulate_match, calculate_attendance, calculate_revenue,
    finalize_show, update_wrestlers_post_show, update_feud, get_feud,
    generate_weekly_event, apply_weekly_event, advance_week,
)


# ─────────────────────────────────────────────────────────────────────────────
# TITLE SCREEN
# ─────────────────────────────────────────────────────────────────────────────

def title_screen():
    clr()
    print(f"""
{BRIGHT_YELLOW}{BOLD}
  ╔══════════════════════════════════════════════════════════════════╗
  ║                                                                  ║
  ║      ██╗    ██╗██████╗ ███████╗███████╗████████╗██╗      ██╗    ║
  ║      ██║    ██║██╔══██╗██╔════╝██╔════╝╚══██╔══╝██║      ██║    ║
  ║      ██║ █╗ ██║██████╔╝█████╗  ███████╗   ██║   ██║      ██║    ║
  ║      ██║███╗██║██╔══██╗██╔══╝  ╚════██║   ██║   ██║      ██║    ║
  ║      ╚███╔███╔╝██║  ██║███████╗███████║   ██║   ███████╗ ██║    ║
  ║       ╚══╝╚══╝ ╚═╝  ╚═╝╚══════╝╚══════╝   ╚═╝   ╚══════╝ ╚═╝    ║
  ║                                                                  ║
  ║          P R O M O T I O N   M A N A G E R                      ║
  ║                                                                  ║
  ╚══════════════════════════════════════════════════════════════════╝
{RESET}""")
    print(f"  {DIM}Book shows. Build stars. Run the business. Survive the chaos.{RESET}\n")


# ─────────────────────────────────────────────────────────────────────────────
# NEW GAME SETUP
# ─────────────────────────────────────────────────────────────────────────────

def setup_new_game() -> Promotion:
    clr()
    header("Start a New Promotion", "Build your empire from the ground up")

    print(f"  {DIM}Every legend starts somewhere. Yours starts now.{RESET}\n")

    name = prompt_string("Promotion name (e.g. Apex Wrestling Federation)")
    abbr = prompt_string("Abbreviation (e.g. AWF, 2-4 letters)").upper()[:4]
    booker = prompt_string("Your name (the Booker)")

    starting_money = 50000

    print(f"\n  {DIM}Starting bank:{RESET} {BRIGHT_GREEN}${starting_money:,}{RESET}")
    print(f"  {DIM}Weekly overhead:{RESET} {BRIGHT_RED}$3,000{RESET}")
    print(f"  {DIM}Reputation:{RESET} {BRIGHT_YELLOW}20 (Local Indie){RESET}")
    print(f"\n  {DIM}You'll need at least 2 wrestlers to book a show.{RESET}")
    print(f"  {DIM}Let's build your initial roster.{RESET}\n")
    pause("Press ENTER to begin creating wrestlers")

    promotion = Promotion(name=name, abbreviation=abbr, booker_name=booker,
                          money=starting_money)

    # Create initial roster (at least 2, up to however many they want)
    wrestlers_created = 0
    min_wrestlers = 4

    while True:
        clr()
        header(f"Roster Builder — {len(promotion.roster)} wrestler(s) created")
        if promotion.roster:
            print(f"  {DIM}Current roster:{RESET}")
            for w in promotion.roster:
                align = alignment_tag(w.alignment)
                print(f"    {BRIGHT_WHITE}{w.display_name}{RESET} {align} "
                      f"{DIM}({w.style}, OVR {w.overall}){RESET}")
            print()

        if len(promotion.roster) >= min_wrestlers:
            keep_going = prompt_yes_no(
                f"Add another wrestler? (you have {len(promotion.roster)})", default=False
            )
            if not keep_going:
                break
        else:
            remaining = min_wrestlers - len(promotion.roster)
            print(f"  {BRIGHT_YELLOW}Create at least {remaining} more wrestler(s) before you start.{RESET}\n")

        w = create_wrestler_wizard(promotion)
        if w:
            promotion.roster.append(w)
            print(f"\n  {BRIGHT_GREEN}✓ {w.display_name} added to the roster!{RESET}")
            pause()

    # Optionally create a title
    if prompt_yes_no("Create your promotion's first championship title?", default=True):
        title = create_title_wizard()
        if title:
            promotion.titles.append(title)
            print(f"\n  {BRIGHT_YELLOW}★ The {title.name} is now in your promotion!{RESET}")
            pause()

    print(f"\n  {BRIGHT_GREEN}{BOLD}Welcome to the business, {booker}.{RESET}")
    print(f"  {BRIGHT_YELLOW}{name} ({abbr}) is OPEN for business!{RESET}\n")
    save_game(promotion)
    pause()
    return promotion


# ─────────────────────────────────────────────────────────────────────────────
# WRESTLER CREATION WIZARD
# ─────────────────────────────────────────────────────────────────────────────

def create_wrestler_wizard(promotion: Promotion) -> Wrestler:
    clr()
    header("Create a Wrestler", "Build their character from the ground up")

    # ── Identity ──────────────────────────────────────────────────────────────
    section("Identity")
    name = prompt_string("Wrestler's full ring name")
    nickname = prompt_string("Nickname / epithet (e.g. 'The Destroyer')", allow_empty=True)

    # ── Gimmick ───────────────────────────────────────────────────────────────
    section("Character / Gimmick")
    print(f"  {DIM}Some examples to spark ideas:{RESET}")
    sample = random.sample(GIMMICK_EXAMPLES, min(5, len(GIMMICK_EXAMPLES)))
    for ex in sample:
        print(f"    {DIM}• {ex}{RESET}")
    print()
    gimmick = prompt_string("Describe their character/gimmick in one sentence")

    # ── Alignment ─────────────────────────────────────────────────────────────
    section("Alignment")
    align_keys = list(ALIGNMENTS.keys())
    align_descs = list(ALIGNMENTS.values())
    align_idx = prompt_choice("Are they a face, heel, or tweener?",
                              [k.upper() for k in align_keys], align_descs)
    alignment = align_keys[align_idx]

    # ── Style ─────────────────────────────────────────────────────────────────
    section("In-Ring Style")
    style_keys = list(STYLES.keys())
    style_descs = list(STYLES.values())
    style_idx = prompt_choice("What is their primary style?",
                              [k.title() for k in style_keys], style_descs)
    style = style_keys[style_idx]

    # ── Stats ─────────────────────────────────────────────────────────────────
    section("Attributes")
    print(f"""  {DIM}Distribute {BRIGHT_YELLOW}250 points{DIM} across 5 attributes.{RESET}
  {DIM}Each starts at {BRIGHT_YELLOW}50{DIM}. Range: 30–100. You have {BRIGHT_YELLOW}0{DIM} extra points to spend.{RESET}
  {DIM}(You can lower some stats to boost others — minimum 30 each){RESET}
""")
    stat_names = {
        "charisma":  "Charisma  — crowd connection, presence, reactions",
        "in_ring":   "In-Ring   — technical ability, match quality",
        "mic_skill": "Mic Skill — talking ability, promo delivery",
        "look":      "Look      — physical appearance, visual impact",
        "toughness": "Toughness — durability, sells, can take punishment",
    }

    stats = {k: 50 for k in stat_names}
    remaining = 0

    print(f"  {DIM}Current values (adjust one by one):{RESET}")
    for stat, label in stat_names.items():
        current = stats[stat]
        print(f"\n  {label}")
        print(f"  {DIM}Current:{RESET} {stat_bar(current)}")
        val = prompt_int(f"Set value", lo=30, hi=100, default=current)
        delta = val - current
        remaining -= delta
        stats[stat] = val

    total_spent = sum(stats.values())
    if total_spent > 250:
        over = total_spent - 250
        print(f"\n  {BRIGHT_RED}You spent {total_spent}/250 points. Reducing highest stats by {over}...{RESET}")
        sorted_stats = sorted(stats, key=lambda k: stats[k], reverse=True)
        for k in sorted_stats:
            if over <= 0:
                break
            reduce = min(over, stats[k] - 30)
            stats[k] -= reduce
            over -= reduce
    elif total_spent < 250:
        under = 250 - total_spent
        print(f"\n  {BRIGHT_YELLOW}You have {under} unspent points — auto-distributing to charisma.{RESET}")
        stats["charisma"] = min(100, stats["charisma"] + under)

    print(f"\n  {DIM}Final stats:{RESET}")
    for stat, label in stat_names.items():
        print(f"    {label.split('—')[0].strip():<12} {stat_bar(stats[stat])}")

    # ── Personality traits ────────────────────────────────────────────────────
    section("Personality Traits")
    print(f"  {DIM}Pick 1–2 traits that define this wrestler's behavior.{RESET}")
    trait_keys = list(PERSONALITY_TRAITS.keys())
    trait_labels = [f"{k.replace('_', ' ').title()} — {v}"
                    for k, v in PERSONALITY_TRAITS.items()]
    trait_indices = prompt_multi_choice(
        "Select traits:", trait_labels, min_picks=1, max_picks=2
    )
    personality = [trait_keys[i] for i in trait_indices]

    # ── Finisher & catchphrase ────────────────────────────────────────────────
    section("Finishing Move & Catchphrase")
    print(f"  {DIM}Some finishing move ideas: {', '.join(random.sample(FINISHER_MOVES, 5))}{RESET}")
    finisher = prompt_string("Name of their finishing move")

    print(f"\n  {DIM}Catchphrase examples: {random.choice(CATCHPHRASES)}{RESET}")
    catchphrase = prompt_string("Their catchphrase (optional)", allow_empty=True)

    # ── Backstory ─────────────────────────────────────────────────────────────
    section("Backstory")
    print(f"  {DIM}(optional — gives them depth, doesn't affect stats){RESET}")
    backstory = prompt_string("A line or two about where they came from", allow_empty=True)

    # ── Salary ───────────────────────────────────────────────────────────────
    section("Contract")
    ovr = sum(stats.values()) // len(stats)
    suggested_salary = max(500, int(ovr * 40))
    print(f"  {DIM}Overall rating: {BRIGHT_WHITE}{ovr}{DIM}. Suggested salary: {BRIGHT_YELLOW}${suggested_salary:,}/show{RESET}")
    salary = prompt_int("Salary per booked show ($)", lo=100, hi=200000,
                        default=suggested_salary)

    contract_weeks = prompt_int("Contract length (weeks)", lo=4, hi=104, default=52)

    # ── Preview ───────────────────────────────────────────────────────────────
    w = Wrestler(
        name=name, nickname=nickname, gimmick=gimmick, alignment=alignment,
        style=style, stats=stats, personality_traits=personality,
        catchphrase=catchphrase, finisher_name=finisher, backstory=backstory,
        salary=salary, contract_weeks_remaining=contract_weeks,
    )

    clr()
    header("Wrestler Preview", "Does this look right?")
    wrestler_card(w)

    if backstory:
        print(f"  {DIM}Backstory:{RESET}\n  {WHITE}{backstory}{RESET}\n")

    if not prompt_yes_no("Add this wrestler to your roster?", default=True):
        print(f"  {DIM}Wrestler discarded.{RESET}")
        return None

    return w


# ─────────────────────────────────────────────────────────────────────────────
# TITLE CREATION
# ─────────────────────────────────────────────────────────────────────────────

def create_title_wizard() -> Title:
    section("Create a Championship")
    name = prompt_string("Championship name (e.g. AWF World Heavyweight Title)")
    prestige = prompt_int("Starting prestige (0-100, higher = more important)", 0, 100, 50)
    return Title(name=name, prestige=prestige)


# ─────────────────────────────────────────────────────────────────────────────
# ROSTER SCREEN
# ─────────────────────────────────────────────────────────────────────────────

def roster_screen(promotion: Promotion):
    while True:
        clr()
        header(f"{promotion.name} — Roster", f"{len(promotion.roster)} wrestlers")

        # Build title-champion map
        champ_map = {}  # wrestler_id -> title_name
        for t in promotion.titles:
            if t.champion_id:
                champ_map[t.champion_id] = t.name

        # Group by alignment
        for align in ["face", "heel", "tweener"]:
            group = [w for w in promotion.roster if w.alignment == align]
            if not group:
                continue
            print(f"\n  {alignment_tag(align)}  {DIM}({len(group)} wrestlers){RESET}")
            print(separator())
            for w in group:
                inj = f" {RED}[INJ {w.injury_weeks_remaining}wk]{RESET}" if w.injured else ""
                champ = f" {BRIGHT_YELLOW}[★ {champ_map[w.id]}]{RESET}" if w.id in champ_map else ""
                contract = f"{BRIGHT_RED}FREE AGENT{RESET}" if w.contract_weeks_remaining <= 0 else \
                           f"{DIM}{w.contract_weeks_remaining}wk{RESET}"
                print(f"    {BOLD}{w.display_name:<30}{RESET}"
                      f" OVR:{BOLD}{w.overall:3d}{RESET}"
                      f" Pop:{popularity_bar(w.popularity)} {w.style:<12}"
                      f" ${w.salary:,}/show  {contract}{inj}{champ}")

        print(f"\n{separator()}")
        options = [
            "View wrestler details",
            "Add a new wrestler",
            "Release a wrestler",
            "Renegotiate contract",
            "Back to main menu",
        ]
        choice = prompt_choice("Roster options:", options)

        if choice == 0:
            _view_wrestler_detail(promotion, champ_map)
        elif choice == 1:
            w = create_wrestler_wizard(promotion)
            if w:
                promotion.roster.append(w)
                print(f"\n  {BRIGHT_GREEN}✓ {w.display_name} added!{RESET}")
                save_game(promotion)
                pause()
        elif choice == 2:
            _release_wrestler(promotion)
        elif choice == 3:
            _renegotiate_contract(promotion)
        elif choice == 4:
            break


def _view_wrestler_detail(promotion: Promotion, champ_map: dict):
    if not promotion.roster:
        return
    names = [w.display_name for w in promotion.roster]
    idx = prompt_choice("Select a wrestler to view:", names)
    w = promotion.roster[idx]
    clr()
    header("Wrestler Profile")
    wrestler_card(w, title_name=champ_map.get(w.id, ""))
    if w.backstory:
        print(f"  {DIM}Backstory:{RESET}\n  {WHITE}{w.backstory}{RESET}\n")
    if w.feuding_with:
        opp = promotion.get_wrestler(w.feuding_with)
        if opp:
            print(f"  {BRIGHT_RED}Current Feud:{RESET} {opp.display_name}")
    pause()


def _release_wrestler(promotion: Promotion):
    names = [w.display_name for w in promotion.roster]
    idx = prompt_choice("Release which wrestler?", names, allow_back=True)
    if idx == -1:
        return
    w = promotion.roster[idx]
    # Check if they're a champion
    for t in promotion.titles:
        if t.champion_id == w.id:
            t.vacate()
            print(f"  {BRIGHT_RED}The {t.name} is now VACANT.{RESET}")
    if prompt_yes_no(f"Release {w.display_name}? This is permanent.", default=False):
        promotion.roster.pop(idx)
        print(f"  {DIM}{w.display_name} has been released.{RESET}")
        save_game(promotion)
        pause()


def _renegotiate_contract(promotion: Promotion):
    names = [w.display_name for w in promotion.roster]
    idx = prompt_choice("Renegotiate with which wrestler?", names, allow_back=True)
    if idx == -1:
        return
    w = promotion.roster[idx]
    print(f"\n  {w.display_name}")
    print(f"  {DIM}Current salary:{RESET} ${w.salary:,}/show")
    print(f"  {DIM}Contract remaining:{RESET} {w.contract_weeks_remaining} weeks")
    new_sal = prompt_int("New salary per show ($)", 100, 500000, w.salary)
    new_weeks = prompt_int("New contract length (weeks)", 4, 104, 52)
    w.salary = new_sal
    w.contract_weeks_remaining = new_weeks
    w.morale = min(100, w.morale + 10)
    print(f"  {BRIGHT_GREEN}Contract updated. {w.display_name}'s morale improved.{RESET}")
    save_game(promotion)
    pause()


# ─────────────────────────────────────────────────────────────────────────────
# TITLES SCREEN
# ─────────────────────────────────────────────────────────────────────────────

def titles_screen(promotion: Promotion):
    while True:
        clr()
        header(f"{promotion.name} — Championships")

        if not promotion.titles:
            print(f"  {DIM}No titles created yet.{RESET}\n")
        else:
            for t in promotion.titles:
                champ_display = f"{BRIGHT_YELLOW}{t.champion_name}{RESET}" \
                    if t.champion_name != "Vacant" else f"{RED}VACANT{RESET}"
                print(f"\n  {BOLD}{BRIGHT_YELLOW}★ {t.name}{RESET}")
                print(f"    {DIM}Champion:{RESET} {champ_display}")
                print(f"    {DIM}Prestige:{RESET} {stat_bar(t.prestige)}")
                print(f"    {DIM}Reigns:{RESET} {len(t.history)}")
                print()

        options = ["Create a new title", "Vacate a title", "Back"]
        choice = prompt_choice("Title options:", options)
        if choice == 0:
            t = create_title_wizard()
            promotion.titles.append(t)
            print(f"\n  {BRIGHT_YELLOW}★ The {t.name} is now active!{RESET}")
            save_game(promotion)
            pause()
        elif choice == 1:
            _vacate_title(promotion)
        elif choice == 2:
            break


def _vacate_title(promotion: Promotion):
    if not promotion.titles:
        return
    names = [t.name for t in promotion.titles]
    idx = prompt_choice("Vacate which title?", names, allow_back=True)
    if idx == -1:
        return
    t = promotion.titles[idx]
    if t.champion_name == "Vacant":
        print(f"  {DIM}Already vacant.{RESET}")
    else:
        if prompt_yes_no(f"Vacate the {t.name}?", default=False):
            t.vacate()
            print(f"  {RED}The {t.name} is now VACANT.{RESET}")
            save_game(promotion)
    pause()


# ─────────────────────────────────────────────────────────────────────────────
# SHOW BOOKING
# ─────────────────────────────────────────────────────────────────────────────

def book_show(promotion: Promotion):
    clr()
    header("Book a Show", "Design the card, choose the venue, run the show")

    active = promotion.active_roster()
    if len(active) < 2:
        print(f"  {RED}You need at least 2 healthy wrestlers to book a show.{RESET}")
        pause()
        return

    # ── Show details ──────────────────────────────────────────────────────────
    section("Show Details")
    show_name = prompt_string("Show name (e.g. Friday Night Chaos, Summerslam)")

    # ── Venue ─────────────────────────────────────────────────────────────────
    section("Venue")
    available = get_available_venues(promotion.reputation)
    if not available:
        available = get_available_venues(0)

    venue_labels = [f"{v[0]:<25} Cap: {v[1]:>6,}  Ticket: ${v[2]}" for v in available]
    venue_descs = [f"Tier: {v[3]}" for v in available]
    venue_idx = prompt_choice("Pick a venue:", venue_labels, venue_descs)
    venue = available[venue_idx]
    venue_name, capacity, base_price, tier = venue

    city = prompt_string(
        "City", default=random_city()
    )
    ticket_price = prompt_int(
        "Ticket price ($)", lo=5, hi=500, default=base_price
    )

    # ── Book matches ──────────────────────────────────────────────────────────
    booked_matches = []       # list of dicts ready for simulation
    used_wrestler_ids = set()

    section("Book the Card")
    print(f"  {DIM}Add matches to your card. You need at least 1 match.{RESET}")
    print(f"  {DIM}The LAST match you add becomes the main event.{RESET}\n")

    while True:
        print(f"\n  {BOLD}Card so far ({len(booked_matches)} matches):{RESET}")
        if booked_matches:
            for i, bm in enumerate(booked_matches):
                main = f" {BRIGHT_YELLOW}[MAIN EVENT]{RESET}" if i == len(booked_matches) - 1 else ""
                stip = f" ({bm['stipulation']})" if bm["stipulation"] != "Standard Match" else ""
                title_txt = f" {BRIGHT_YELLOW}[{bm['title_name']} on the line]{RESET}" \
                    if bm.get("title_name") else ""
                print(f"    {i+1}. {bm['w1_name']} vs {bm['w2_name']}"
                      f" → {BRIGHT_GREEN}{bm['winner_name']}{RESET} wins"
                      f"{stip}{title_txt}{main}")
        else:
            print(f"    {DIM}(no matches yet){RESET}")

        print()
        can_add = len(active) - len(used_wrestler_ids) >= 2
        options = []
        if can_add:
            options.append("Add a match")
        if booked_matches:
            options.append("Remove last match")
            options.append("Run the show!")
        options.append("Cancel (back to menu)")

        choice = prompt_choice("What would you like to do?", options)
        label = options[choice]

        if label == "Add a match":
            match_data = _book_one_match(promotion, active, used_wrestler_ids, booked_matches)
            if match_data:
                booked_matches.append(match_data)
                used_wrestler_ids.add(match_data["w1_id"])
                used_wrestler_ids.add(match_data["w2_id"])

        elif label == "Remove last match":
            removed = booked_matches.pop()
            used_wrestler_ids.discard(removed["w1_id"])
            used_wrestler_ids.discard(removed["w2_id"])
            print(f"  {DIM}Removed last match.{RESET}")

        elif label == "Run the show!":
            if not booked_matches:
                print(f"  {RED}Add at least one match first.{RESET}")
                continue
            break

        elif label == "Cancel (back to menu)":
            return

    # ── Run the show ──────────────────────────────────────────────────────────
    show = Show(
        name=show_name, venue_name=venue_name, venue_city=city,
        venue_capacity=capacity, ticket_price=ticket_price,
        week=promotion.week,
    )

    _run_show(promotion, show, booked_matches)


def _book_one_match(promotion, active, used_ids, booked_so_far):
    """Interactive wizard to book a single match. Returns a dict or None."""
    clr()
    section("Book a Match")

    # Select participants (from active, not yet used)
    available_for_match = [w for w in active if w.id not in used_ids]
    if len(available_for_match) < 2:
        print(f"  {RED}Not enough available wrestlers.{RESET}")
        pause()
        return None

    names = [f"{w.display_name} ({w.style}, OVR {w.overall}, Pop {w.popularity})"
             for w in available_for_match]

    print(f"  {DIM}Select participant 1:{RESET}")
    idx1 = prompt_choice("Participant 1:", names)
    w1 = available_for_match[idx1]

    remaining = [w for w in available_for_match if w.id != w1.id]
    names2 = [f"{w.display_name} ({w.style}, OVR {w.overall}, Pop {w.popularity})"
              for w in remaining]
    print(f"\n  {DIM}Select participant 2:{RESET}")
    idx2 = prompt_choice("Participant 2:", names2)
    w2 = remaining[idx2]

    # Stipulation
    stip_idx = prompt_choice("Stipulation:", STIPULATIONS)
    stipulation = STIPULATIONS[stip_idx]

    # Winner
    both = [w1, w2]
    winner_idx = prompt_choice(
        "Who wins?",
        [f"{w.display_name} ({alignment_tag(w.alignment)})" for w in both],
    )
    winner = both[winner_idx]
    loser = both[1 - winner_idx]

    # Title match?
    title = None
    eligible_titles = []
    for t in promotion.titles:
        # Champion must be in the match, or title is vacant
        if t.champion_id in {w1.id, w2.id} or not t.champion_id:
            eligible_titles.append(t)

    if eligible_titles:
        if prompt_yes_no("Put a title on the line?", default=False):
            t_names = [t.name for t in eligible_titles]
            t_idx = prompt_choice("Which title?", t_names)
            title = eligible_titles[t_idx]

    return {
        "w1_id": w1.id, "w1_name": w1.display_name,
        "w2_id": w2.id, "w2_name": w2.display_name,
        "winner_id": winner.id, "winner_name": winner.display_name,
        "loser_id": loser.id, "loser_name": loser.display_name,
        "stipulation": stipulation,
        "title_id": title.id if title else None,
        "title_name": title.name if title else None,
    }


# ─────────────────────────────────────────────────────────────────────────────
# SHOW SIMULATION / PLAYBACK
# ─────────────────────────────────────────────────────────────────────────────

def _run_show(promotion: Promotion, show: Show, booked_matches: list):
    """Simulate all matches and display results."""
    clr()

    # Calculate attendance
    booked_ids = set()
    for bm in booked_matches:
        booked_ids.add(bm["w1_id"])
        booked_ids.add(bm["w2_id"])
    booked_wrestlers = [promotion.get_wrestler(wid) for wid in booked_ids]
    booked_wrestlers = [w for w in booked_wrestlers if w]
    avg_star_power = sum(w.star_power for w in booked_wrestlers) / max(1, len(booked_wrestlers))

    show.attendance = calculate_attendance(promotion, show.venue_capacity, avg_star_power)
    avg_pop = sum(w.popularity for w in booked_wrestlers) / max(1, len(booked_wrestlers))
    show.revenue = calculate_revenue(show.attendance, show.ticket_price, avg_pop, promotion)

    # Show intro
    header(f"LIVE: {show.name.upper()}",
           f"{show.venue_name}, {show.venue_city} — Week {show.week}")

    fill_pct = int(show.attendance / show.venue_capacity * 100)
    typewriter(
        f"  Tonight's crowd: {BRIGHT_YELLOW}{show.attendance:,}{RESET} fans "
        f"({fill_pct}% capacity). "
        f"Ticket revenue: {money(show.attendance * show.ticket_price)}",
        delay=0.01,
    )
    print()
    drama_pause(0.5)

    # Simulate each match
    for i, bm in enumerate(booked_matches):
        is_main = i == len(booked_matches) - 1
        w1 = promotion.get_wrestler(bm["w1_id"])
        w2 = promotion.get_wrestler(bm["w2_id"])
        winner_w = promotion.get_wrestler(bm["winner_id"])
        title = promotion.get_title(bm["title_id"]) if bm.get("title_id") else None

        if not w1 or not w2 or not winner_w:
            continue

        # Check for existing feud
        feud = get_feud(promotion, w1.id, w2.id)
        feud_heat = feud.heat if feud else 0

        result = simulate_match(
            participants=[w1, w2],
            winner=winner_w,
            stipulation=bm["stipulation"],
            title=title,
            feud_heat=feud_heat,
            is_main_event=is_main,
        )
        show.matches.append(result)

        # Display match
        stip_txt = f"  {DIM}({result.stipulation}){RESET}" if result.stipulation != "Standard Match" else ""
        title_txt = f"  {BRIGHT_YELLOW}[{result.title_name} on the line]{RESET}" \
            if result.title_name else ""

        if is_main:
            print(f"\n{BRIGHT_YELLOW}{BOLD}{'═'*70}{RESET}")
            print(f"  {BRIGHT_YELLOW}{BOLD}★ MAIN EVENT ★{RESET}")
        else:
            print(f"\n{separator()}")
            print(f"  {BOLD}Match {i+1}{RESET}")

        print(f"  {BRIGHT_WHITE}{BOLD}{w1.display_name}{RESET} {DIM}vs{RESET} "
              f"{BRIGHT_WHITE}{BOLD}{w2.display_name}{RESET}{stip_txt}{title_txt}")
        print()
        drama_pause(0.3)

        # Narrative
        for line in result.summary.split("\n"):
            narrative_line(line)
        print()

        match_rating_display(result.rating)
        print(f"  {DIM}Crowd heat:{RESET} {heat_color(result.crowd_heat)}")

        if result.was_title_change and result.title_name:
            print(f"\n  {BRIGHT_YELLOW}{BOLD}  ★ NEW CHAMPION! ★  {RESET}")
            print(f"  {BRIGHT_YELLOW}  {winner_w.display_name} is your new {result.title_name}!{RESET}")
            title.award_to(winner_w, promotion.week)

        # Update feud
        update_feud(promotion, w1, w2, result)

        drama_pause(0.5)
        if i < len(booked_matches) - 1:
            input(f"\n  {DIM}[Next match — press ENTER]{RESET}")

    # ── Post-show summary ─────────────────────────────────────────────────────
    print(f"\n{BRIGHT_YELLOW}{BOLD}{'═'*70}{RESET}")
    print(f"  {BRIGHT_YELLOW}{BOLD}SHOW RESULTS: {show.name.upper()}{RESET}")
    print(f"{BRIGHT_YELLOW}{BOLD}{'═'*70}{RESET}\n")

    changes = finalize_show(show, promotion)
    post_msgs = update_wrestlers_post_show(show, promotion, promotion.week)

    # Financial summary
    salary_cost = changes.get("salary_cost", 0)
    net = show.revenue - salary_cost
    print(f"  {BOLD}Financial Breakdown:{RESET}")
    print(f"    Attendance:       {BRIGHT_WHITE}{show.attendance:,}{RESET} / {show.venue_capacity:,}")
    print(f"    Ticket + merch:   {money(show.revenue)}")
    print(f"    Talent cost:      {money(-salary_cost)}")
    print(f"    Net this show:    {money(net)}")
    print(f"    Bank balance:     {money(promotion.money)}\n")

    # Match card summary
    print(f"  {BOLD}Match Ratings:{RESET}")
    for i, m in enumerate(show.matches):
        main_tag = f" {BRIGHT_YELLOW}[MAIN]{RESET}" if i == len(show.matches)-1 else ""
        print(f"    {m.participants[0]} vs {m.participants[1]:<30} "
              f"{stars(m.rating)}{main_tag}")
    print(f"\n  {BOLD}Show Rating:{RESET} {stars(show.overall_rating)} "
          f"({show.overall_rating:.2f}/5.00)")

    # Reputation
    rep_delta = changes.get("rep_delta", 0)
    if rep_delta > 0:
        print(f"\n  {BRIGHT_GREEN}Reputation +{rep_delta} → {promotion.reputation} "
              f"({reputation_tier(promotion.reputation)}){RESET}")
    elif rep_delta < 0:
        print(f"\n  {BRIGHT_RED}Reputation {rep_delta} → {promotion.reputation} "
              f"({reputation_tier(promotion.reputation)}){RESET}")

    # Post-show news
    if post_msgs:
        print(f"\n  {BOLD}Post-Show Report:{RESET}")
        for msg in post_msgs:
            print(f"    {BRIGHT_MAGENTA}►{RESET} {msg}")

    # Save
    promotion.show_history.append(show)
    save_game(promotion)

    pause()


# ─────────────────────────────────────────────────────────────────────────────
# FINANCES SCREEN
# ─────────────────────────────────────────────────────────────────────────────

def finances_screen(promotion: Promotion):
    clr()
    header(f"{promotion.name} — Financials", f"Week {promotion.week}")

    print(f"  {BOLD}Current Balance:{RESET}  {money(promotion.money)}")
    print(f"  {BOLD}Total Revenue:{RESET}    {money(promotion.total_revenue)}")
    print(f"  {BOLD}Shows Run:{RESET}        {promotion.total_shows}")
    print(f"  {BOLD}Weekly Overhead:{RESET}  {money(-promotion.weekly_overhead)}\n")

    # Roster payroll
    weekly_talent = sum(w.salary for w in promotion.roster)
    print(f"  {BOLD}Roster ({len(promotion.roster)} wrestlers):{RESET}")
    print(f"    Estimated payroll/show: {money(-weekly_talent)}")
    for w in sorted(promotion.roster, key=lambda x: -x.salary):
        print(f"    {w.display_name:<35} {money(w.salary)}/show")

    print(f"\n  {BOLD}Show History:{RESET}")
    if not promotion.show_history:
        print(f"    {DIM}No shows yet.{RESET}")
    else:
        for s in promotion.show_history[-10:]:
            print(f"    Week {s.week}: {s.name:<30} "
                  f"Att: {s.attendance:>6,}  "
                  f"Rev: {money(s.revenue)}  "
                  f"Rating: {stars(s.overall_rating)}")

    pause()


# ─────────────────────────────────────────────────────────────────────────────
# WEEKLY EVENTS (ADVANCE WEEK)
# ─────────────────────────────────────────────────────────────────────────────

def advance_week_screen(promotion: Promotion):
    clr()
    header(f"Advancing to Week {promotion.week + 1}", "Processing weekly events...")
    drama_pause(0.4)

    # Weekly admin (overhead, heals, contracts, feud decay)
    admin_msgs = advance_week(promotion)

    print(f"  {BOLD}Weekly Admin:{RESET}")
    print(f"    {DIM}Overhead paid:{RESET} {money(-promotion.weekly_overhead)}")
    print(f"    {DIM}Bank balance:{RESET} {money(promotion.money)}")
    for msg in admin_msgs:
        col = BRIGHT_RED if "WARNING" in msg or "INJURY" in msg or "walked" in msg else \
              BRIGHT_GREEN if "recovered" in msg or "re-signed" in msg else BRIGHT_YELLOW
        print(f"    {col}► {msg}{RESET}")

    # Random event
    print(f"\n  {BOLD}Weekly News:{RESET}")
    event = generate_weekly_event(promotion)

    if not event:
        print(f"    {DIM}A quiet week. Nothing unusual to report.{RESET}")
    else:
        print(f"\n  {BRIGHT_YELLOW}{BOLD}▶ {event['title']}{RESET}")
        print(f"    {WHITE}{event['message']}{RESET}")

        if _handle_event_interactively(promotion, event):
            follow_up = apply_weekly_event(promotion, event)
            for msg in follow_up:
                print(f"    {BRIGHT_GREEN}► {msg}{RESET}")

    save_game(promotion)
    pause()


def _handle_event_interactively(promotion: Promotion, event: dict) -> bool:
    """
    Present interactive choices for events that need decisions.
    Returns True if apply_weekly_event should be called.
    """
    eid = event["id"]

    if eid == "contract_demand":
        w = promotion.get_wrestler(event.get("wrestler_id", ""))
        if not w:
            return True
        new_sal = event["new_salary"]
        print(f"\n  {DIM}Current salary:{RESET} ${w.salary:,}/show  "
              f"→  {DIM}Demanded:{RESET} {BRIGHT_YELLOW}${new_sal:,}/show{RESET}")
        choice = prompt_choice(
            "How do you respond?",
            [
                f"Accept their demand (${new_sal:,}/show)",
                f"Counter-offer",
                "Refuse — let them sulk",
            ],
        )
        if choice == 0:
            w.salary = new_sal
            w.morale = min(100, w.morale + 15)
            print(f"  {BRIGHT_GREEN}{w.display_name} is thrilled with the new deal.{RESET}")
        elif choice == 1:
            counter = prompt_int("Your counter-offer ($/show)", 100, 500000, w.salary)
            w.salary = counter
            if counter >= new_sal * 0.85:
                w.morale = min(100, w.morale + 8)
                print(f"  {BRIGHT_GREEN}{w.display_name} accepted the counter.{RESET}")
            else:
                w.morale = max(0, w.morale - 20)
                print(f"  {RED}{w.display_name} is unhappy with the counter.{RESET}")
        else:
            w.morale = max(0, w.morale - 25)
            print(f"  {RED}{w.display_name}'s morale is now {w.morale}.{RESET}")
            if "mercenary" in w.personality_traits and w.morale < 30:
                print(f"  {BRIGHT_RED}{w.display_name} has quit!{RESET}")
                promotion.roster.remove(w)
        return False

    elif eid == "turn_request":
        w = promotion.get_wrestler(event.get("wrestler_id", ""))
        if not w:
            return True
        new_align = event["new_alignment"]
        print(f"\n  {w.display_name} wants to go {alignment_tag(new_align)}.")
        if prompt_yes_no("Grant the turn?", default=True):
            old = w.alignment
            w.alignment = new_align
            w.morale = min(100, w.morale + 20)
            print(f"  {BRIGHT_GREEN}{w.display_name} has turned {new_align.upper()}!{RESET}")
        else:
            w.morale = max(0, w.morale - 10)
            print(f"  {RED}{w.display_name} is not happy about being kept where they are.{RESET}")
        return False

    elif eid == "free_agent":
        name = event["name"]
        salary = event["salary"]
        print(f"\n  {name} is available.  Asking: {BRIGHT_YELLOW}${salary:,}/show{RESET}")
        if prompt_yes_no("Sign them?", default=True):
            contract_weeks = prompt_int("Contract length (weeks)", 4, 104, 26)
            # Generate a random wrestler for the free agent
            import random as _r
            from models import STYLES, ALIGNMENTS
            stats = {k: _r.randint(30, 80) for k in
                     ["charisma", "in_ring", "mic_skill", "look", "toughness"]}
            new_w = Wrestler(
                name=name,
                alignment=_r.choice(list(ALIGNMENTS.keys())),
                style=_r.choice(list(STYLES.keys())),
                stats=stats,
                salary=salary,
                contract_weeks_remaining=contract_weeks,
                popularity=_r.randint(5, 35),
            )
            promotion.roster.append(new_w)
            print(f"  {BRIGHT_GREEN}{name} has signed with {promotion.name}!{RESET}")
        return False

    elif eid == "locker_room_fight":
        w1 = promotion.get_wrestler(event.get("id1", ""))
        w2 = promotion.get_wrestler(event.get("id2", ""))
        if w1:
            w1.morale = max(0, w1.morale - 10)
        if w2:
            w2.morale = max(0, w2.morale - 10)
        print(f"  {RED}Both wrestlers' morale has taken a hit.{RESET}")
        choice = prompt_choice(
            "How do you handle it?",
            [
                "Call a meeting — smooth it over (costs you $500 in goodwill gifts)",
                "Separate their schedules going forward",
                "Do nothing — let them sort it out",
            ]
        )
        if choice == 0:
            promotion.money -= 500
            if w1:
                w1.morale = min(100, w1.morale + 8)
            if w2:
                w2.morale = min(100, w2.morale + 8)
        elif choice == 1:
            print(f"  {DIM}Their schedules will be managed separately.{RESET}")
        else:
            if random.random() < 0.3:
                print(f"  {BRIGHT_RED}It escalated. Someone's getting suspended.{RESET}")
                if w1:
                    w1.morale = max(0, w1.morale - 15)
        return False

    # Default: return True to apply standard effects
    return True


# ─────────────────────────────────────────────────────────────────────────────
# FEUDS / STORYLINES SCREEN
# ─────────────────────────────────────────────────────────────────────────────

def feuds_screen(promotion: Promotion):
    clr()
    header("Active Feuds & Storylines")

    if not promotion.feuds:
        print(f"  {DIM}No active feuds. Book rematches to develop rivalries.{RESET}\n")
    else:
        for f in promotion.feuds:
            heat_val = f.heat
            bar = stat_bar(heat_val)
            print(f"\n  {BOLD}{f.wrestler1_name}{RESET} vs {BOLD}{f.wrestler2_name}{RESET}")
            print(f"    Heat: {bar}  Matches: {f.matches_held}  Weeks running: {f.weeks_running}")

    pause()


# ─────────────────────────────────────────────────────────────────────────────
# PROMOTION STATUS (mini dashboard)
# ─────────────────────────────────────────────────────────────────────────────

def print_status_bar(promotion: Promotion):
    """Print a compact status line at the top of the main menu."""
    stars_of_show = ""
    if promotion.show_history:
        last = promotion.show_history[-1]
        stars_of_show = f"  Last show: {stars(last.overall_rating)}"

    healthy = len(promotion.active_roster())
    total = len(promotion.roster)
    inj = total - healthy

    print(f"\n  {DIM}Week:{RESET} {BOLD}{promotion.week}{RESET}  "
          f"{DIM}Rep:{RESET} {BOLD}{promotion.reputation}{RESET} {reputation_tier(promotion.reputation)}  "
          f"{DIM}Bank:{RESET} {money(promotion.money)}  "
          f"{DIM}Roster:{RESET} {BOLD}{healthy}/{total}{RESET}"
          + (f"  {RED}({inj} injured){RESET}" if inj else "")
          + stars_of_show)
    print(separator())


# ─────────────────────────────────────────────────────────────────────────────
# MAIN MENU
# ─────────────────────────────────────────────────────────────────────────────

def main_menu(promotion: Promotion):
    while True:
        clr()
        header(f"{promotion.name.upper()} — {promotion.abbreviation}",
               f"Head Booker: {promotion.booker_name}")
        print_status_bar(promotion)

        options = [
            f"{BRIGHT_GREEN}Book a Show{RESET}           — Design a card and run it",
            f"{CYAN}Manage Roster{RESET}         — View, sign, or release wrestlers",
            f"{BRIGHT_YELLOW}Championships{RESET}         — View and manage your titles",
            f"{MAGENTA}Feuds & Storylines{RESET}    — Track active rivalries",
            f"{BRIGHT_BLUE}Finances{RESET}              — Revenue, costs, history",
            f"{BRIGHT_WHITE}Advance Week{RESET}          — Process weekly events & pay costs",
            f"{RED}Save & Quit{RESET}",
        ]

        idx = prompt_choice("Main Menu:", options)

        if idx == 0:
            book_show(promotion)
        elif idx == 1:
            roster_screen(promotion)
        elif idx == 2:
            titles_screen(promotion)
        elif idx == 3:
            feuds_screen(promotion)
        elif idx == 4:
            finances_screen(promotion)
        elif idx == 5:
            advance_week_screen(promotion)
        elif idx == 6:
            save_game(promotion)
            print(f"\n  {BRIGHT_GREEN}Game saved. See you at the arena, {promotion.booker_name}.{RESET}\n")
            break


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    title_screen()

    if save_exists():
        print(f"  {BRIGHT_GREEN}Save file found!{RESET}\n")
        choice = prompt_choice(
            "What would you like to do?",
            ["Continue saved game", "Start a new game (overwrites save)", "Quit"],
        )
        if choice == 0:
            promotion = load_game()
            if not promotion:
                print(f"  {RED}Error loading save. Starting new game.{RESET}")
                promotion = setup_new_game()
        elif choice == 1:
            delete_save()
            promotion = setup_new_game()
        else:
            print(f"\n  {DIM}Goodbye.{RESET}\n")
            sys.exit(0)
    else:
        print(f"  {DIM}No save found. Let's start fresh.{RESET}\n")
        pause()
        promotion = setup_new_game()

    main_menu(promotion)


if __name__ == "__main__":
    main()
