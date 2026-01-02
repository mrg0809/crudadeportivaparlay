from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class GameRenderRequest(BaseModel):
    game_id: str
    sport: str


class PicksRenderRequest(BaseModel):
    episode_id: str
    game_id: str
    sport: str


class StatsRenderRequest(BaseModel):
    episode_id: str


class TeamInfo(BaseModel):
    id: str
    name: str
    short_name: Optional[str]
    logo_url: Optional[str]


class GameInfo(BaseModel):
    id: str
    sport: str
    league: str
    home_team: TeamInfo
    away_team: TeamInfo
    game_datetime: datetime
    venue: Optional[str]


class PickInfo(BaseModel):
    participant_name: str
    picked_team_id: str
    picked_team_name: str


class ParticipantStats(BaseModel):
    participant_name: str
    correct_picks: int
    total_picks: int
    accuracy_percentage: float
