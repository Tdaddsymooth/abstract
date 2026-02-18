"""
models.py - Data models for the Wrestling Promotion Game
"""
import uuid
from dataclasses import dataclass, field
from typing import List, Dict, Optional


STYLES = {
    "technical":   "Submission artist, counter-wrestler, mat-based",
    "brawler":     "Hard-hitting, street-fight psychology, never backs down",
    "high-flyer":  "Aerial attacks, high risk/reward, crowd-pleasing dives",
    "powerhouse":  "Overwhelming strength, big slams, unstoppable presence",
    "showman":     "Theatrics, crowd manipulation, dramatic timing",
    "all-rounder": "Balanced and adaptable, no obvious weaknesses",
}

ALIGNMENTS = {
    "face":    "Hero — crowd cheers, fights fair (mostly)",
    "heel":    "Villain — crowd boos, cheats to win, cuts despised promos",
    "tweener": "Neither fully good nor evil — the crowd is split",
}

PERSONALITY_TRAITS = {
    "reliable":           "Never misses shows, always delivers solid work",
    "diva":               "Demands top billing — morale craters if not pushed",
    "locker_room_leader": "Lifts everyone's morale just by being there",
    "troublemaker":       "Causes drama; weekly incidents possible",
    "road_warrior":       "Never gets injured, handles brutal schedules",
    "glass_cannon":       "Injury-prone, but breathtaking when healthy (+10 in-ring)",
    "company_man":        "Loyal — won't leave even when contract expires",
    "mercenary":          "Motivated by money; will jump ship for a better deal",
    "fan_favorite":       "Popularity swings are doubled — wins rocket, losses crater",
    "dark_horse":         "Randomly delivers show-stealing performances",
}

STIPULATIONS = [
    "Standard Match",
    "No Disqualification",
    "Falls Count Anywhere",
    "Steel Cage",
    "Ladder Match",
    "Last Man Standing",
    "Submission Only",
    "Texas Death Match",
    "Iron Man Match (30 min)",
    "Street Fight",
    "Lumberjack Match",
    "Tables Match",
    "First Blood",
    "Tornado Tag",
]


def new_id():
    return str(uuid.uuid4())[:8]


@dataclass
class Wrestler:
    name: str
    nickname: str = ""
    gimmick: str = ""
    alignment: str = "face"
    style: str = "all-rounder"
    stats: Dict[str, int] = field(default_factory=lambda: {
        "charisma":  50,
        "in_ring":   50,
        "mic_skill": 50,
        "look":      50,
        "toughness": 50,
    })
    popularity: int = 10       # 0-100, overall crowd recognition
    morale: int = 75           # 0-100, how happy they are
    salary: int = 2000         # per show booked
    personality_traits: List[str] = field(default_factory=list)
    catchphrase: str = ""
    finisher_name: str = "The Finisher"
    backstory: str = ""
    id: str = field(default_factory=new_id)
    wins: int = 0
    losses: int = 0
    title_reigns: int = 0
    injured: bool = False
    injury_weeks_remaining: int = 0
    contract_weeks_remaining: int = 52
    consecutive_no_main: int = 0   # tracks weeks without main event (for divas)
    feuding_with: Optional[str] = None  # wrestler id of current feud opponent

    @property
    def overall(self) -> int:
        base = sum(self.stats.values()) // len(self.stats)
        if "glass_cannon" in self.personality_traits:
            base += 10
        return min(base, 99)

    @property
    def display_name(self) -> str:
        if self.nickname:
            return f'"{self.nickname}" {self.name}'
        return self.name

    @property
    def star_power(self) -> int:
        """Blend of popularity and charisma — how much they draw."""
        return (self.popularity * 2 + self.stats["charisma"]) // 3

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "nickname": self.nickname,
            "gimmick": self.gimmick,
            "alignment": self.alignment,
            "style": self.style,
            "stats": self.stats,
            "popularity": self.popularity,
            "morale": self.morale,
            "salary": self.salary,
            "personality_traits": self.personality_traits,
            "catchphrase": self.catchphrase,
            "finisher_name": self.finisher_name,
            "backstory": self.backstory,
            "id": self.id,
            "wins": self.wins,
            "losses": self.losses,
            "title_reigns": self.title_reigns,
            "injured": self.injured,
            "injury_weeks_remaining": self.injury_weeks_remaining,
            "contract_weeks_remaining": self.contract_weeks_remaining,
            "consecutive_no_main": self.consecutive_no_main,
            "feuding_with": self.feuding_with,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Wrestler":
        return cls(**d)


@dataclass
class Title:
    name: str
    prestige: int = 50          # 0-100
    champion_id: Optional[str] = None
    champion_name: str = "Vacant"
    id: str = field(default_factory=new_id)
    history: List[Dict] = field(default_factory=list)  # list of reign dicts

    def award_to(self, wrestler: "Wrestler", week: int):
        if self.champion_id:
            self.history.append({
                "champion": self.champion_name,
                "lost_week": week,
            })
        self.champion_id = wrestler.id
        self.champion_name = wrestler.display_name
        wrestler.title_reigns += 1
        self.prestige = min(100, self.prestige + 3)

    def vacate(self):
        self.champion_id = None
        self.champion_name = "Vacant"

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "prestige": self.prestige,
            "champion_id": self.champion_id,
            "champion_name": self.champion_name,
            "id": self.id,
            "history": self.history,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Title":
        return cls(**d)


@dataclass
class MatchResult:
    participants: List[str]      # display names
    participant_ids: List[str]
    winner: str                  # display name
    winner_id: str
    stipulation: str
    rating: float                # 0.0 – 5.0
    crowd_heat: str              # "dead", "warm", "hot", "nuclear"
    summary: str                 # narrative text
    title_id: Optional[str] = None
    title_name: Optional[str] = None
    was_title_change: bool = False

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d: dict) -> "MatchResult":
        return cls(**d)


@dataclass
class Show:
    name: str
    venue_name: str
    venue_city: str
    venue_capacity: int
    ticket_price: float
    week: int
    matches: List[MatchResult] = field(default_factory=list)
    revenue: float = 0.0
    attendance: int = 0
    overall_rating: float = 0.0
    summary: str = ""
    id: str = field(default_factory=new_id)

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "venue_name": self.venue_name,
            "venue_city": self.venue_city,
            "venue_capacity": self.venue_capacity,
            "ticket_price": self.ticket_price,
            "week": self.week,
            "matches": [m.to_dict() for m in self.matches],
            "revenue": self.revenue,
            "attendance": self.attendance,
            "overall_rating": self.overall_rating,
            "summary": self.summary,
            "id": self.id,
        }
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Show":
        matches = [MatchResult.from_dict(m) for m in d.pop("matches", [])]
        s = cls(**d)
        s.matches = matches
        return s


@dataclass
class Feud:
    wrestler1_id: str
    wrestler2_id: str
    wrestler1_name: str
    wrestler2_name: str
    heat: int = 30          # 0-100: how hot the feud is
    weeks_running: int = 0
    matches_held: int = 0
    id: str = field(default_factory=new_id)

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d: dict) -> "Feud":
        return cls(**d)


@dataclass
class Promotion:
    name: str
    abbreviation: str
    booker_name: str
    money: float = 50000.0
    reputation: int = 20
    week: int = 1
    total_revenue: float = 0.0
    total_shows: int = 0
    roster: List[Wrestler] = field(default_factory=list)
    titles: List[Title] = field(default_factory=list)
    show_history: List[Show] = field(default_factory=list)
    feuds: List[Feud] = field(default_factory=list)

    # Weekly overhead (paid on ADVANCE WEEK)
    weekly_overhead: float = 3000.0

    def get_wrestler(self, wid: str) -> Optional[Wrestler]:
        for w in self.roster:
            if w.id == wid:
                return w
        return None

    def get_title(self, tid: str) -> Optional[Title]:
        for t in self.titles:
            if t.id == tid:
                return t
        return None

    def active_roster(self) -> List[Wrestler]:
        """Wrestlers not injured."""
        return [w for w in self.roster if not w.injured]

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "abbreviation": self.abbreviation,
            "booker_name": self.booker_name,
            "money": self.money,
            "reputation": self.reputation,
            "week": self.week,
            "total_revenue": self.total_revenue,
            "total_shows": self.total_shows,
            "weekly_overhead": self.weekly_overhead,
            "roster": [w.to_dict() for w in self.roster],
            "titles": [t.to_dict() for t in self.titles],
            "show_history": [s.to_dict() for s in self.show_history],
            "feuds": [f.to_dict() for f in self.feuds],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Promotion":
        roster = [Wrestler.from_dict(w) for w in d.pop("roster", [])]
        titles = [Title.from_dict(t) for t in d.pop("titles", [])]
        show_history = [Show.from_dict(s) for s in d.pop("show_history", [])]
        feuds = [Feud.from_dict(f) for f in d.pop("feuds", [])]
        p = cls(**d)
        p.roster = roster
        p.titles = titles
        p.show_history = show_history
        p.feuds = feuds
        return p
