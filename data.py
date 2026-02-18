"""
data.py - Static game data: venues, gimmick templates, narrative snippets,
          finisher move names, and save/load helpers.
"""
import json
import os
import random

SAVE_FILE = os.path.join(os.path.dirname(__file__), "save.json")

# ── Venues ────────────────────────────────────────────────────────────────────
# Each tier unlocks at a reputation threshold.

VENUES = [
    # (name_template, capacity, base_ticket_price, rep_required, tier_name)
    ("Legion Hall",         300,    10,  0,  "Bingo Hall"),
    ("Community Center",    500,    12,  0,  "Bingo Hall"),
    ("Bar & Grill",         400,    10,  0,  "Bingo Hall"),
    ("VFW Post",            350,    10,  0,  "Bingo Hall"),
    ("High School Gym",     600,    13,  10, "Small Venue"),
    ("Armory",              750,    14,  10, "Small Venue"),
    ("Recreation Center",   800,    15,  10, "Small Venue"),
    ("Convention Center",  1200,    18,  25, "Medium Venue"),
    ("Civic Center",       1500,    20,  25, "Medium Venue"),
    ("Expo Hall",          2000,    22,  25, "Medium Venue"),
    ("Theatre",            2500,    25,  35, "Theatre"),
    ("Casino Ballroom",    3000,    28,  35, "Theatre"),
    ("County Fairgrounds", 4000,    22,  40, "Outdoor"),
    ("Small Arena",        5000,    30,  50, "Arena"),
    ("Mid-Size Arena",     8000,    35,  55, "Arena"),
    ("City Arena",        10000,    40,  60, "Arena"),
    ("Large Arena",       15000,    45,  70, "Large Arena"),
    ("Coliseum",          18000,    50,  75, "Large Arena"),
    ("Major Arena",       20000,    55,  80, "Major Arena"),
    ("Stadium",           50000,    75,  90, "Stadium"),
]

CITIES = [
    "New York, NY", "Los Angeles, CA", "Chicago, IL", "Houston, TX",
    "Philadelphia, PA", "Phoenix, AZ", "San Antonio, TX", "San Diego, CA",
    "Dallas, TX", "Detroit, MI", "Nashville, TN", "Memphis, TN",
    "Atlanta, GA", "Miami, FL", "Boston, MA", "Seattle, WA",
    "Denver, CO", "Minneapolis, MN", "Cleveland, OH", "Cincinnati, OH",
    "St. Louis, MO", "Pittsburgh, PA", "Baltimore, MD", "Tampa, FL",
    "Orlando, FL", "Charlotte, NC", "Indianapolis, IN", "Kansas City, MO",
    "Las Vegas, NV", "Salt Lake City, UT", "Tulsa, OK", "Buffalo, NY",
]

# ── Gimmick prompts / suggestions ─────────────────────────────────────────────

GIMMICK_EXAMPLES = [
    "The Monster — An unstoppable force of nature who destroys everything in his path.",
    "The Showman — Lives for the spotlight; everything is a performance.",
    "The Technician — Cold, methodical, obsessed with in-ring perfection.",
    "The Cult Leader — Leads a devoted following; speaks in cryptic prophecy.",
    "The Cowboy — Old-school tough; rides into town and cleans it up.",
    "The Corporate Champion — Backed by management; wins through politics.",
    "The Street Punk — Grew up fighting; has nothing to lose.",
    "The Aristocrat — Born to wealth; looks down on the common fan.",
    "The Unstoppable Machine — Robotic, silent, speaks only through violence.",
    "The Con Artist — Cheats, lies, steals — and is charming about it.",
    "The Doomsday Prophet — Warns of apocalypse; violence is deliverance.",
    "The Legend — Been around forever; legacy is everything.",
    "The Prodigy — Young and gifted; every veteran wants to test them.",
    "The Mercenary — Works for whoever pays; no loyalty, only money.",
    "The Comeback Kid — Always knocked down, always gets back up.",
    "The Outlaw — Plays by their own rules; refuses to be tamed.",
    "The Exotic — Flamboyant, theatrical, larger than life in every way.",
    "The Patriot — Fights for their country; the flag is sacred.",
    "The Underdog — Nobody believes in them — except the crowd.",
    "The Chosen One — Destined for greatness (or so they believe).",
]

FINISHER_MOVES = [
    # Technical
    "The Crossface", "The Anaconda Vice", "The Walls", "The Sharpshooter",
    "The Figure Four", "The Gogoplata", "The Kimura Lock", "The Texas Cloverleaf",
    # Power
    "The Tombstone", "The Jackhammer", "The Powerbomb", "The Chokeslam",
    "The Piledriver", "The F-5", "The Last Ride", "The AA",
    # Strikes
    "The Superkick", "The Punt", "The Busaiku Knee", "The Skull-Crushing Finale",
    "The GTS", "The RKO", "The Stunner", "The Spear",
    # Aerial
    "The Shooting Star Press", "The Swanton Bomb", "The 450 Splash",
    "The Frog Splash", "The Spiral Tap", "The Corkscrew Moonsault",
    "The Phoenix Splash", "The Dragonrana",
    # Flashy
    "The Pedigree", "The Sweet Chin Music", "The Diamond Cutter",
    "The Running Knee", "The Bitter End", "The Fall of Man",
    "The Last Chapter", "The End of Days",
]

CATCHPHRASES = [
    "And THAT'S the bottom line!",
    "This is my yard now.",
    "You can't see me.",
    "If you smelllll what I'm cooking!",
    "I am the best there is, the best there was, and the best there ever will be.",
    "Do you know who I am?",
    "Nothing personal. It's just business.",
    "I AM a God.",
    "Tick... tock.",
    "You don't deserve me.",
    "I will not be denied.",
    "No mercy. No remorse. No apology.",
]

# ── Style matchup chemistry ───────────────────────────────────────────────────
# Certain style matchups produce better matches.
# Positive = bonus, negative = penalty, 0 = neutral

STYLE_CHEMISTRY = {
    ("technical", "high-flyer"):  0.4,
    ("high-flyer", "technical"):  0.4,
    ("brawler",   "showman"):     0.3,
    ("showman",   "brawler"):     0.3,
    ("powerhouse","technical"):   0.5,
    ("technical", "powerhouse"):  0.5,
    ("high-flyer","powerhouse"):  0.4,
    ("powerhouse","high-flyer"):  0.4,
    ("showman",   "technical"):   0.2,
    ("technical", "showman"):     0.2,
    ("brawler",   "brawler"):    -0.2,
    ("powerhouse","powerhouse"): -0.3,
    ("showman",   "showman"):    -0.1,
}

# ── Match narrative templates ─────────────────────────────────────────────────

OPENINGS_NEUTRAL = [
    "{w1} and {w2} circle the ring sizing each other up. The crowd buzzes with anticipation.",
    "The bell rings and both competitors lock up immediately in a collar-and-elbow tie-up.",
    "{w1} stares down {w2} — neither willing to make the first move. The tension is electric.",
    "Immediately {w1} grabs a side headlock, wrestling {w2} to the canvas with crisp technique.",
]

OPENINGS_HEEL_ATTACK = [
    "{heel} attacks {face} from behind before the bell even rings! The referee can barely restore order!",
    "{heel} cheap shots {face} during the pre-match staredown — this one is already personal.",
    "Without warning, {heel} rakes {face}'s eyes and starts putting the boots to them in the corner!",
]

OPENINGS_HOT = [
    "The roof nearly comes off the building as {w1} and {w2} make their entrances!",
    "This crowd has been waiting for this one all night. Both competitors get massive reactions.",
    "{w1} wastes no time — straight to the middle of the ring and the fight is ON!",
]

CONTROL_HEEL = [
    "{heel} grounds {face} with a headlock, grinding them down slowly as the crowd rallies.",
    "A low blow behind the referee's back! {heel} takes control with that dirty tactic.",
    "{heel} uses the ropes for leverage, choking {face} until the count of four.",
    "{heel} jawjacks with the crowd, slapping {face} dismissively. Pure arrogance.",
    "{heel}'s manager pulls {face}'s leg from the outside — this ref has lost all control!",
]

CONTROL_FACE = [
    "{face} fights back with a flurry of right hands! The crowd erupts!",
    "{face} kips up and hits a running clothesline — and another! The momentum has shifted!",
    "Body slam! {face} is fired up and the crowd is on their feet!",
    "{face} connects with a spine-rattling suplex. {heel} rolls to the outside to regroup.",
]

SPOTS_BY_STYLE = {
    "technical": [
        "{w} floats over into a perfectly executed suplex, bridging for a near-fall!",
        "{w} slaps on a wrist-lock, twisting the arm at an unnatural angle!",
        "{w} drops down for a deep arm-drag, showcasing flawless fundamentals.",
        "{w} catches the arm and rolls through into a crucifix pin! ONE — TWO — KICKOUT!",
    ],
    "brawler": [
        "{w} unleashes a thunderous right hand that echoes through the building!",
        "{w} grabs a steel chair — wait, the ref steps in before disaster strikes.",
        "{w} whips {opp} into the steel steps! That's gotta have rattled their teeth!",
        "{w} bites the forehead of {opp}! The ref warns them but the damage is done.",
    ],
    "high-flyer": [
        "{w} springboards off the top rope — BEAUTIFUL crossbody! The crowd GASPS!",
        "{w} launches off the second rope with a gravity-defying moonsault!",
        "{w} scales the turnbuckle and leaps with a spinning crossbody to the outside! INSANE!",
        "A perfectly executed hurricanrana sends {opp} across the ring!",
    ],
    "powerhouse": [
        "{w} snatches {opp} right out of the air and drives them into the mat!",
        "{w} press-slams {opp} over the top rope — {opp} crashes to the floor!",
        "{w} squeezes {opp} in a bearhug — you can hear the ribs straining from here!",
        "{w} military-presses {opp} and LAUNCHES them into the corner with tremendous force!",
    ],
    "showman": [
        "{w} pauses to absorb the crowd reaction — milking every moment for drama.",
        "{w} does a slow strut across the ring, pointing at their head. Pure mind games.",
        "{w} cups their ear — taunting the crowd into booing them even louder. It works.",
        "{w} drops to one knee and spreads their arms wide — vintage theatrics!",
    ],
    "all-rounder": [
        "{w} chains together a suplex, a neckbreaker, and a bridging pin in one smooth sequence!",
        "{w} displays incredible ring awareness, countering everything {opp} throws at them.",
        "{w} reaches into the toolbox — a perfectly-timed dropkick stops {opp} in their tracks.",
        "{w} works methodically, picking apart every limb of {opp} with surgical precision.",
    ],
}

NEAR_FALLS = [
    "ONE... TWO... {loser} kicks out at two! The crowd can't believe it!",
    "The referee's hand hits the mat — ONE... TWO... {loser} throws the shoulder up!",
    "A desperate roll-up! ONE — TWO — {loser} gets out! That was so close!",
    "Somehow {loser} finds a way to kick out! This match has taken on a life of its own!",
    "{winner} can't believe it — {loser} refuses to stay down!",
    "The crowd is on their feet — ONE... TWO... {loser} KICKS OUT! UNBELIEVABLE!",
]

FINISHES_CLEAN = [
    "{winner} locks in the {finisher}! {loser} has nowhere to go — the tap out comes!",
    "{winner} PLANTS {loser} with the {finisher}! ONE — TWO — THREE! It's over!",
    "Out of nowhere — the {finisher}! {loser} never saw it coming! THREE COUNT!",
    "{winner} hits the {finisher} with picture-perfect form. ONE... TWO... THREE!",
]

FINISHES_DIRTY = [
    "{winner} grabs the tights! ONE — TWO — THREE! Highway robbery!",
    "Distraction from ringside — {winner} rolls up {loser} and gets the tainted three count!",
    "{winner} uses the ropes for leverage on the pin! The referee doesn't see it!",
    "A foreign object comes out of nowhere — {winner} cracks {loser} and steals the win!",
]

FINISHES_SUBMISSION = [
    "{loser} taps! {loser} TAPS! The {finisher} is locked in and {loser} has no choice!",
    "{winner} wrenches back on the {finisher} — {loser}'s arm is extended to its limit. Tap out!",
]

CROWD_HEAT_LABELS = ["dead", "warm", "hot", "nuclear"]

# ── Random weekly events ──────────────────────────────────────────────────────

WEEKLY_EVENTS = [
    {
        "id": "injury",
        "weight": 15,
        "title": "Injury Report",
        "template": "{name} has suffered a {injury_type} and will be out for {weeks} week(s).",
        "injury_types": ["knee injury", "shoulder injury", "back spasm", "torn muscle",
                         "concussion", "broken rib", "ankle injury", "hamstring tear"],
    },
    {
        "id": "contract_demand",
        "weight": 12,
        "title": "Contract Dispute",
        "template": "{name} is demanding a raise. They want ${new_salary:,}/show or they walk.",
    },
    {
        "id": "breakout",
        "weight": 10,
        "title": "Breakout Buzz",
        "template": "Online chatter has exploded around {name}! Fans are calling them the future.",
    },
    {
        "id": "turn_request",
        "weight": 8,
        "title": "Character Direction",
        "template": "{name} has come to you privately. They want to switch alignment.",
    },
    {
        "id": "locker_room_fight",
        "weight": 8,
        "title": "Locker Room Incident",
        "template": "{name1} and {name2} got into a heated altercation backstage. Tensions are high.",
    },
    {
        "id": "media_buzz",
        "weight": 10,
        "title": "Media Coverage",
        "template": "A major outlet ran a story on your promotion. {type}",
        "types": [
            ("good",  "The piece was glowing — fans are talking. Reputation +5."),
            ("bad",   "The article raised concerns about your show quality. Reputation -3."),
            ("good",  "A major podcast featured {name} — their popularity is spiking."),
        ],
    },
    {
        "id": "free_agent",
        "weight": 10,
        "title": "Free Agent Available",
        "template": "A free agent has reached out — {name} is looking for a home.",
    },
    {
        "id": "morale_boost",
        "weight": 8,
        "title": "Team Spirit",
        "template": "The roster had a team dinner. Morale is up across the board.",
    },
    {
        "id": "sponsor",
        "weight": 6,
        "title": "Sponsorship Offer",
        "template": "A local business wants to sponsor your next show. They're offering ${amount:,}.",
    },
    {
        "id": "retirement",
        "weight": 4,
        "title": "Retirement Whispers",
        "template": "{name} has quietly mentioned to you they may be winding down their career.",
    },
    {
        "id": "dream_match_buzz",
        "weight": 8,
        "title": "Fan Demand",
        "template": "Fans online are clamoring for {name1} vs {name2}. Book it and they'll come.",
    },
    {
        "id": "troublemaker_incident",
        "weight": 7,
        "title": "Incident Report",
        "template": "{name} caused a scene at a public appearance. Your phone is blowing up.",
    },
    {
        "id": "hot_feud",
        "weight": 7,
        "title": "Feud Goes Viral",
        "template": "The {name1} vs {name2} feud is getting attention far beyond your usual audience.",
    },
]

FREE_AGENT_NAMES = [
    "The Destroyer", "Kid Lightning", "Mad Dog Morrison", "Alexis Storm",
    "El Toro Loco", "The Phantom", "Samantha Blaze", "Brick Steele",
    "Vince Carnage", "Reina de la Noche", "The Iceman", "Wildfire Jack",
    "Countess Von Doom", "The Serpent", "Thunder Montana", "Neon Nightmare",
]

# ── Save / Load ───────────────────────────────────────────────────────────────

def save_game(promotion) -> None:
    from models import Promotion
    data = promotion.to_dict()
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=2)


def load_game():
    from models import Promotion
    if not os.path.exists(SAVE_FILE):
        return None
    with open(SAVE_FILE, "r") as f:
        data = json.load(f)
    return Promotion.from_dict(data)


def save_exists() -> bool:
    return os.path.exists(SAVE_FILE)


def delete_save() -> None:
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)


# ── Venue helpers ─────────────────────────────────────────────────────────────

def get_available_venues(reputation: int) -> list:
    """Return venues unlocked at this reputation level."""
    return [(v[0], v[1], v[2], v[4]) for v in VENUES if v[3] <= reputation]


def random_city() -> str:
    return random.choice(CITIES)
