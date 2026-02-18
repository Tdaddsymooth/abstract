"""
engine.py - Game simulation engine:
  - Match simulation with narrative generation
  - Show simulation (attendance, revenue)
  - Post-show stat updates
  - Weekly event system
  - Feud management
"""
import random
import math
from typing import List, Tuple, Optional

from models import Wrestler, Title, MatchResult, Show, Feud, Promotion, STIPULATIONS
from data import (
    STYLE_CHEMISTRY, OPENINGS_NEUTRAL, OPENINGS_HEEL_ATTACK, OPENINGS_HOT,
    CONTROL_HEEL, CONTROL_FACE, SPOTS_BY_STYLE, NEAR_FALLS, FINISHES_CLEAN,
    FINISHES_DIRTY, FINISHES_SUBMISSION, WEEKLY_EVENTS, FREE_AGENT_NAMES,
    CROWD_HEAT_LABELS,
)


# ─────────────────────────────────────────────────────────────────────────────
# MATCH SIMULATION
# ─────────────────────────────────────────────────────────────────────────────

def simulate_match(
    participants: List[Wrestler],
    winner: Wrestler,
    stipulation: str,
    title: Optional[Title] = None,
    feud_heat: int = 0,
    is_main_event: bool = False,
) -> MatchResult:
    """
    Simulate a match and return a MatchResult with narrative.
    The booker has already decided the winner; we determine the quality.
    """
    loser = next(w for w in participants if w.id != winner.id)

    # ── Calculate raw match rating ────────────────────────────────────────────
    avg_in_ring = sum(w.stats["in_ring"] for w in participants) / len(participants)
    avg_charisma = sum(w.stats["charisma"] for w in participants) / len(participants)
    avg_pop = sum(w.popularity for w in participants) / len(participants)

    base = (avg_in_ring * 0.50 + avg_charisma * 0.25 + avg_pop * 0.25) / 100 * 5.0

    # Style chemistry bonus
    if len(participants) == 2:
        pair = (participants[0].style, participants[1].style)
        chemistry = STYLE_CHEMISTRY.get(pair, 0.0)
        base += chemistry

    # Stipulation bonus
    stip_bonuses = {
        "Steel Cage": 0.3, "Ladder Match": 0.4, "No Disqualification": 0.2,
        "Falls Count Anywhere": 0.2, "Last Man Standing": 0.35,
        "Texas Death Match": 0.4, "Iron Man Match (30 min)": 0.5,
        "Street Fight": 0.25, "Tables Match": 0.2, "First Blood": 0.15,
    }
    base += stip_bonuses.get(stipulation, 0.0)

    # Title match prestige
    if title:
        base += title.prestige / 200.0  # up to +0.5 for 100 prestige

    # Feud heat bonus
    base += feud_heat / 400.0  # up to +0.25

    # Main event bonus
    if is_main_event:
        base += 0.15

    # Morale modifier
    avg_morale = sum(w.morale for w in participants) / len(participants)
    morale_mod = (avg_morale - 50) / 500.0   # –0.1 to +0.1
    base += morale_mod

    # Personality trait modifiers
    for w in participants:
        if "reliable" in w.personality_traits:
            base += 0.05
        if "glass_cannon" in w.personality_traits:
            base += 0.10
        if "dark_horse" in w.personality_traits and random.random() < 0.15:
            base += 0.5  # breakout bonus

    # Random variance ±0.5
    variance = random.uniform(-0.5, 0.5)
    rating = max(0.25, min(5.0, base + variance))
    # Round to nearest quarter star
    rating = round(rating * 4) / 4

    # ── Crowd heat ────────────────────────────────────────────────────────────
    crowd_score = (avg_pop * 0.6 + avg_charisma * 0.4) / 100
    crowd_score += feud_heat / 200.0
    if is_main_event:
        crowd_score += 0.1
    crowd_score = max(0.0, min(1.0, crowd_score + random.uniform(-0.15, 0.15)))

    if crowd_score < 0.25:
        heat_label = "dead"
    elif crowd_score < 0.55:
        heat_label = "warm"
    elif crowd_score < 0.80:
        heat_label = "hot"
    else:
        heat_label = "nuclear"

    # ── Generate narrative ────────────────────────────────────────────────────
    summary = _build_narrative(
        participants, winner, loser, stipulation, title, heat_label, rating
    )

    # ── Title change? ─────────────────────────────────────────────────────────
    was_title_change = False
    if title and title.champion_id and title.champion_id != winner.id:
        was_title_change = True
    elif title and not title.champion_id:
        was_title_change = True  # winning a vacant title

    return MatchResult(
        participants=[w.display_name for w in participants],
        participant_ids=[w.id for w in participants],
        winner=winner.display_name,
        winner_id=winner.id,
        stipulation=stipulation,
        rating=rating,
        crowd_heat=heat_label,
        summary=summary,
        title_id=title.id if title else None,
        title_name=title.name if title else None,
        was_title_change=was_title_change,
    )


def _build_narrative(
    participants: List[Wrestler],
    winner: Wrestler,
    loser: Wrestler,
    stipulation: str,
    title: Optional[Title],
    heat_label: str,
    rating: float,
) -> str:
    """Build match narrative text from templates."""
    lines = []
    w1, w2 = participants[0], participants[1] if len(participants) > 1 else participants[0]

    face = next((w for w in participants if w.alignment == "face"), winner)
    heel = next((w for w in participants if w.alignment == "heel"), loser)
    # If no clear face/heel, default
    if face == heel:
        face = w1
        heel = w2

    def fmt(template: str, **extra) -> str:
        return template.format(
            w1=w1.display_name, w2=w2.display_name,
            face=face.display_name, heel=heel.display_name,
            winner=winner.display_name, loser=loser.display_name,
            finisher=winner.finisher_name,
            **extra,
        )

    # Opening
    if heat_label in ("hot", "nuclear"):
        opening = random.choice(OPENINGS_HOT)
    elif heel.alignment == "heel" and random.random() < 0.4:
        opening = random.choice(OPENINGS_HEEL_ATTACK)
    else:
        opening = random.choice(OPENINGS_NEUTRAL)
    lines.append(fmt(opening))

    # Control segment
    if heel != face:
        # Heel gets early control with some probability
        if random.random() < 0.55:
            control = random.choice(CONTROL_HEEL)
            lines.append(fmt(control))
        else:
            control = random.choice(CONTROL_FACE)
            lines.append(fmt(control))

    # Signature spots (1–3 based on rating)
    spot_count = max(1, int(rating))
    for _ in range(min(spot_count, 3)):
        w = random.choice(participants)
        opp = loser if w == winner else winner
        style_spots = SPOTS_BY_STYLE.get(w.style, SPOTS_BY_STYLE["all-rounder"])
        spot = random.choice(style_spots)
        # Some spots reference opponent, replace placeholder
        spot_text = spot.replace("{opp}", opp.display_name)
        lines.append(fmt(spot_text.replace("{w}", w.display_name)))

    # Near fall (if high-rated match)
    if rating >= 3.0:
        near = random.choice(NEAR_FALLS)
        lines.append(fmt(near))

    # Second near fall if 4+ stars
    if rating >= 4.0:
        near2 = random.choice([n for n in NEAR_FALLS if n != near])
        lines.append(fmt(near2))

    # Finish
    heel_winner = winner.alignment == "heel"
    is_submission = stipulation == "Submission Only" or random.random() < 0.2
    is_dirty = heel_winner and random.random() < 0.45

    if is_dirty:
        finish = random.choice(FINISHES_DIRTY)
    elif is_submission:
        finish = random.choice(FINISHES_SUBMISSION)
    else:
        finish = random.choice(FINISHES_CLEAN)
    lines.append(fmt(finish))

    # Title change line
    if title:
        if not title.champion_id:
            lines.append(
                f"{winner.display_name} is crowned the FIRST {title.name}! "
                f"History is made here tonight!"
            )
        elif winner.id != title.champion_id:
            lines.append(
                f"WE HAVE A NEW {title.name.upper()}! "
                f"{winner.display_name} has ended the reign of {title.champion_name}!"
            )
        else:
            lines.append(
                f"{winner.display_name} retains the {title.name}! "
                f"The champion survives!"
            )

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# SHOW SIMULATION — ATTENDANCE & REVENUE
# ─────────────────────────────────────────────────────────────────────────────

def calculate_attendance(
    promotion: Promotion,
    capacity: int,
    card_star_power: float,  # average popularity of booked wrestlers (0-100)
) -> int:
    """Calculate attendance for a show."""
    rep_factor = promotion.reputation / 100.0      # 0 → 1
    star_factor = card_star_power / 100.0          # 0 → 1

    base_fill = (rep_factor * 0.55 + star_factor * 0.45)
    fill = max(0.05, min(0.98, base_fill + random.uniform(-0.10, 0.10)))

    return max(50, int(capacity * fill))


def calculate_revenue(
    attendance: int,
    ticket_price: float,
    avg_popularity: float,
    promotion: Promotion,
) -> float:
    """Ticket + merchandise revenue."""
    ticket_rev = attendance * ticket_price
    # Merch: 8% of ticket revenue, scaled by avg popularity
    merch_rate = 0.04 + (avg_popularity / 100.0) * 0.10
    merch_rev = ticket_rev * merch_rate
    return ticket_rev + merch_rev


def finalize_show(show: Show, promotion: Promotion) -> dict:
    """
    After matches are simulated, compute overall rating and update reputation.
    Returns a dict of changes for display.
    """
    if not show.matches:
        return {}

    ratings = [m.rating for m in show.matches]
    show.overall_rating = sum(ratings) / len(ratings)

    # Reputation change
    if show.overall_rating >= 4.0:
        rep_delta = random.randint(3, 6)
    elif show.overall_rating >= 3.0:
        rep_delta = random.randint(1, 3)
    elif show.overall_rating >= 2.0:
        rep_delta = 0
    elif show.overall_rating >= 1.0:
        rep_delta = random.randint(-2, 0)
    else:
        rep_delta = random.randint(-4, -2)

    promotion.reputation = max(0, min(100, promotion.reputation + rep_delta))
    promotion.money += show.revenue
    promotion.total_revenue += show.revenue
    promotion.total_shows += 1

    # Pay salaries for wrestlers on the card
    booked_ids = set()
    for m in show.matches:
        booked_ids.update(m.participant_ids)
    salary_cost = 0.0
    for wid in booked_ids:
        w = promotion.get_wrestler(wid)
        if w:
            salary_cost += w.salary
    promotion.money -= salary_cost

    return {
        "rep_delta": rep_delta,
        "salary_cost": salary_cost,
    }


# ─────────────────────────────────────────────────────────────────────────────
# POST-SHOW STAT UPDATES
# ─────────────────────────────────────────────────────────────────────────────

def update_wrestlers_post_show(
    show: Show,
    promotion: Promotion,
    week: int,
) -> List[str]:
    """
    Update wrestler stats after a show.
    Returns list of notable change messages.
    """
    messages = []
    booked_ids = set()

    for match_idx, match in enumerate(show.matches):
        is_main = match_idx == len(show.matches) - 1
        winner_w = promotion.get_wrestler(match.winner_id)
        losers = [promotion.get_wrestler(lid)
                  for lid in match.participant_ids
                  if lid != match.winner_id]
        losers = [l for l in losers if l]

        if winner_w:
            booked_ids.add(winner_w.id)
            winner_w.wins += 1

            # Popularity gain for winner
            pop_gain = _popularity_gain(
                winner_w, match.rating, match.crowd_heat, win=True
            )
            winner_w.popularity = min(100, winner_w.popularity + pop_gain)

            # Morale boost for win
            morale_gain = 5 if is_main else 3
            winner_w.morale = min(100, winner_w.morale + morale_gain)
            winner_w.consecutive_no_main = 0 if is_main else winner_w.consecutive_no_main

            if pop_gain >= 5:
                messages.append(
                    f"{winner_w.display_name}'s popularity surged after their win! "
                    f"(+{pop_gain} pop)"
                )

        for loser_w in losers:
            booked_ids.add(loser_w.id)
            loser_w.losses += 1

            pop_loss = _popularity_gain(
                loser_w, match.rating, match.crowd_heat, win=False
            )
            loser_w.popularity = max(0, loser_w.popularity + pop_loss)

            morale_loss = 5 if is_main else 2
            loser_w.morale = max(0, loser_w.morale - morale_loss)

            # Injury chance (unless road_warrior)
            if "road_warrior" not in loser_w.personality_traits:
                injury_mult = 3.0 if "glass_cannon" in loser_w.personality_traits else 1.0
                danger = {
                    "Standard Match": 0.02,
                    "No Disqualification": 0.05,
                    "Steel Cage": 0.07,
                    "Ladder Match": 0.10,
                    "Texas Death Match": 0.12,
                    "Last Man Standing": 0.10,
                    "Tables Match": 0.06,
                    "First Blood": 0.04,
                }.get(match.stipulation, 0.03)
                if random.random() < danger * injury_mult:
                    weeks_out = random.randint(1, 6)
                    loser_w.injured = True
                    loser_w.injury_weeks_remaining = weeks_out
                    messages.append(
                        f"INJURY: {loser_w.display_name} is hurt after the match! "
                        f"Out for {weeks_out} week(s)."
                    )

        # Title updates
        if match.was_title_change and match.title_id:
            title = promotion.get_title(match.title_id)
            if title and winner_w:
                title.award_to(winner_w, week)

    # Wrestlers NOT on the card lose a little morale (feeling forgotten)
    for w in promotion.roster:
        if w.id not in booked_ids and not w.injured:
            w.morale = max(0, w.morale - 2)
            if "diva" in w.personality_traits:
                w.consecutive_no_main += 1
                if w.consecutive_no_main >= 3:
                    messages.append(
                        f"DIVA ALERT: {w.display_name} is furious about being "
                        f"overlooked for three shows. Morale: {w.morale}."
                    )

    # Locker room leader boost
    leaders = [w for w in promotion.roster
               if "locker_room_leader" in w.personality_traits and w.id in booked_ids]
    if leaders:
        for w in promotion.roster:
            if w.id not in [l.id for l in leaders]:
                w.morale = min(100, w.morale + 3)
        messages.append(
            f"{leaders[0].display_name} lifted the whole locker room tonight. (+3 morale all)"
        )

    return messages


def _popularity_gain(w: Wrestler, rating: float, heat: str, win: bool) -> int:
    """Calculate popularity change from a match."""
    base = int(rating)  # 0–5
    if win:
        delta = base + {"dead": 0, "warm": 1, "hot": 2, "nuclear": 4}.get(heat, 0)
    else:
        delta = -(base + {"dead": 0, "warm": 1, "hot": 2, "nuclear": 3}.get(heat, 0))
        delta = max(delta, -3)  # cap loss

    if "fan_favorite" in w.personality_traits:
        delta = int(delta * 1.75)
    if "dark_horse" in w.personality_traits and win and random.random() < 0.2:
        delta += 5

    return delta


# ─────────────────────────────────────────────────────────────────────────────
# FEUD MANAGEMENT
# ─────────────────────────────────────────────────────────────────────────────

def get_feud(promotion: Promotion, id1: str, id2: str) -> Optional[Feud]:
    for f in promotion.feuds:
        if {f.wrestler1_id, f.wrestler2_id} == {id1, id2}:
            return f
    return None


def update_feud(promotion: Promotion, w1: Wrestler, w2: Wrestler, match: MatchResult):
    """Create or update a feud after a match."""
    feud = get_feud(promotion, w1.id, w2.id)
    if not feud:
        feud = Feud(
            wrestler1_id=w1.id, wrestler2_id=w2.id,
            wrestler1_name=w1.display_name, wrestler2_name=w2.display_name,
        )
        promotion.feuds.append(feud)
    feud.matches_held += 1
    feud.weeks_running += 1
    # Heat grows with good matches but cools for repeat bouts
    heat_gain = int(match.rating * 10) - (feud.matches_held * 3)
    feud.heat = max(0, min(100, feud.heat + heat_gain))

    # Link wrestlers to feud
    w1.feuding_with = w2.id
    w2.feuding_with = w1.id


def decay_feuds(promotion: Promotion):
    """Cool off feuds that haven't had a match this week."""
    for feud in promotion.feuds:
        feud.heat = max(0, feud.heat - 5)
    # Remove dead feuds
    promotion.feuds = [f for f in promotion.feuds if f.heat > 0]


# ─────────────────────────────────────────────────────────────────────────────
# WEEKLY EVENTS
# ─────────────────────────────────────────────────────────────────────────────

def generate_weekly_event(promotion: Promotion) -> Optional[dict]:
    """
    50% chance of a weekly event. Returns event dict or None.
    """
    if random.random() > 0.60:
        return None
    if not promotion.roster:
        return None

    # Filter to events that make sense for this promotion
    pool = list(WEEKLY_EVENTS)

    # Weighted random selection
    weights = [e["weight"] for e in pool]
    event_template = random.choices(pool, weights=weights, k=1)[0]

    roster = promotion.roster
    active = promotion.active_roster()
    if not active:
        active = roster

    event = {"id": event_template["id"], "title": event_template["title"]}

    if event_template["id"] == "injury":
        # Pick non-injured wrestler (prefer active)
        candidates = [w for w in active if not w.injured]
        if not candidates:
            return None
        w = random.choice(candidates)
        # road_warriors can't be injured
        if "road_warrior" in w.personality_traits:
            return None
        weeks = random.randint(1, 8)
        if "glass_cannon" in w.personality_traits:
            weeks = random.randint(2, 12)
        inj_type = random.choice(event_template["injury_types"])
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "weeks": weeks,
            "injury_type": inj_type,
            "message": event_template["template"].format(
                name=w.display_name, injury_type=inj_type, weeks=weeks
            ),
        })

    elif event_template["id"] == "contract_demand":
        w = random.choice(active)
        new_sal = int(w.salary * random.uniform(1.25, 1.75))
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "new_salary": new_sal,
            "message": event_template["template"].format(
                name=w.display_name, new_salary=new_sal
            ),
        })

    elif event_template["id"] == "breakout":
        w = random.choice(active)
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "pop_gain": random.randint(5, 15),
            "message": event_template["template"].format(name=w.display_name),
        })

    elif event_template["id"] == "turn_request":
        w = random.choice(active)
        new_align = "heel" if w.alignment == "face" else "face"
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "new_alignment": new_align,
            "message": event_template["template"].format(name=w.display_name),
        })

    elif event_template["id"] == "locker_room_fight":
        if len(active) < 2:
            return None
        pair = random.sample(active, 2)
        event.update({
            "name1": pair[0].display_name, "id1": pair[0].id,
            "name2": pair[1].display_name, "id2": pair[1].id,
            "message": event_template["template"].format(
                name1=pair[0].display_name, name2=pair[1].display_name
            ),
        })

    elif event_template["id"] == "media_buzz":
        w = random.choice(active)
        buzz_type, buzz_msg = random.choice(event_template["types"])
        full_msg = buzz_msg.replace("{name}", w.display_name)
        rep_delta = 5 if buzz_type == "good" else -3
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "buzz_type": buzz_type,
            "rep_delta": rep_delta,
            "message": f"Media Coverage: {full_msg}",
        })

    elif event_template["id"] == "free_agent":
        fa_name = random.choice(FREE_AGENT_NAMES)
        salary = random.randint(1500, 8000)
        event.update({
            "name": fa_name,
            "salary": salary,
            "message": event_template["template"].format(name=fa_name),
        })

    elif event_template["id"] == "morale_boost":
        event.update({"message": event_template["template"]})

    elif event_template["id"] == "sponsor":
        amount = random.choice([500, 1000, 1500, 2500, 5000])
        event.update({
            "amount": amount,
            "message": event_template["template"].format(amount=amount),
        })

    elif event_template["id"] == "retirement":
        veterans = sorted(active, key=lambda w: w.wins + w.losses, reverse=True)
        if not veterans:
            return None
        w = random.choice(veterans[:3])
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "message": event_template["template"].format(name=w.display_name),
        })

    elif event_template["id"] == "dream_match_buzz":
        if len(active) < 2:
            return None
        pair = random.sample(active, 2)
        event.update({
            "name1": pair[0].display_name, "id1": pair[0].id,
            "name2": pair[1].display_name, "id2": pair[1].id,
            "message": event_template["template"].format(
                name1=pair[0].display_name, name2=pair[1].display_name
            ),
        })

    elif event_template["id"] == "troublemaker_incident":
        troublemakers = [w for w in active if "troublemaker" in w.personality_traits]
        if not troublemakers:
            troublemakers = active
        w = random.choice(troublemakers)
        event.update({
            "wrestler_id": w.id,
            "name": w.display_name,
            "message": event_template["template"].format(name=w.display_name),
        })

    elif event_template["id"] == "hot_feud":
        if len(promotion.feuds) == 0:
            if len(active) < 2:
                return None
            pair = random.sample(active, 2)
            name1, name2 = pair[0].display_name, pair[1].display_name
        else:
            feud = random.choice(promotion.feuds)
            name1, name2 = feud.wrestler1_name, feud.wrestler2_name
        event.update({
            "name1": name1, "name2": name2,
            "message": event_template["template"].format(name1=name1, name2=name2),
        })

    return event


def apply_weekly_event(promotion: Promotion, event: dict) -> List[str]:
    """
    Apply the effects of a weekly event to the promotion.
    Returns a list of follow-up messages.
    """
    messages = []
    eid = event["id"]

    if eid == "injury":
        w = promotion.get_wrestler(event.get("wrestler_id", ""))
        if w:
            w.injured = True
            w.injury_weeks_remaining = event["weeks"]
            messages.append(f"{w.display_name} is now marked INJURED.")

    elif eid == "breakout":
        w = promotion.get_wrestler(event.get("wrestler_id", ""))
        if w:
            gain = event.get("pop_gain", 8)
            w.popularity = min(100, w.popularity + gain)
            messages.append(f"{w.display_name} popularity +{gain} → {w.popularity}")

    elif eid == "media_buzz":
        delta = event.get("rep_delta", 0)
        promotion.reputation = max(0, min(100, promotion.reputation + delta))
        messages.append(f"Reputation change: {'+' if delta >= 0 else ''}{delta}")

    elif eid == "morale_boost":
        for w in promotion.roster:
            w.morale = min(100, w.morale + 8)
        messages.append("All roster morale +8")

    elif eid == "sponsor":
        amount = event.get("amount", 1000)
        promotion.money += amount
        messages.append(f"${amount:,} added to your bank.")

    elif eid == "troublemaker_incident":
        w = promotion.get_wrestler(event.get("wrestler_id", ""))
        if w:
            pop_loss = random.randint(3, 10)
            w.popularity = max(0, w.popularity - pop_loss)
            rep_loss = random.randint(1, 4)
            promotion.reputation = max(0, promotion.reputation - rep_loss)
            messages.append(
                f"{w.display_name} popularity -{pop_loss}. Promotion rep -{rep_loss}."
            )

    return messages


# ─────────────────────────────────────────────────────────────────────────────
# ADVANCE WEEK
# ─────────────────────────────────────────────────────────────────────────────

def advance_week(promotion: Promotion) -> List[str]:
    """
    Tick one week forward:
    - Pay overhead
    - Heal injured wrestlers
    - Tick contracts
    - Cool feuds
    Returns list of messages.
    """
    messages = []

    # Pay weekly overhead
    promotion.money -= promotion.weekly_overhead
    if promotion.money < 0:
        messages.append(
            f"WARNING: You are ${abs(promotion.money):,.0f} in the hole! "
            "Risk of closure if you can't recover."
        )

    # Heal injured
    for w in promotion.roster:
        if w.injured:
            w.injury_weeks_remaining -= 1
            if w.injury_weeks_remaining <= 0:
                w.injured = False
                w.injury_weeks_remaining = 0
                messages.append(f"{w.display_name} has recovered from injury and is cleared!")

    # Tick contracts
    expired = []
    for w in promotion.roster:
        w.contract_weeks_remaining -= 1
        if w.contract_weeks_remaining <= 0:
            expired.append(w)
    for w in expired:
        if "company_man" in w.personality_traits:
            w.contract_weeks_remaining = 26  # auto-renews on fair terms
            messages.append(
                f"{w.display_name}'s contract expired but they re-signed "
                f"(Company Man). 26 weeks renewed."
            )
        elif "mercenary" in w.personality_traits:
            promotion.roster.remove(w)
            messages.append(
                f"{w.display_name}'s contract expired. As a mercenary, "
                "they walked immediately."
            )
        else:
            messages.append(
                f"CONTRACT EXPIRED: {w.display_name} is now a free agent — "
                "go to Manage Roster to re-sign them."
            )
            w.contract_weeks_remaining = 0  # Keep them but flag

    # Natural morale drift (slight decay without attention)
    for w in promotion.roster:
        if w.morale > 60:
            w.morale = max(60, w.morale - 1)

    # Feud decay
    decay_feuds(promotion)

    # Advance week counter
    promotion.week += 1

    return messages
