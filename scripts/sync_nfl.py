#!/usr/bin/env python3
"""
NFL Data Sync Script
Fetches NFL games data from API-Sports and stores in Supabase
"""

import os
import sys
import argparse
import requests
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


class NFLSync:
    def __init__(self):
        self.api_key = os.getenv("API_SPORTS_KEY")
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not all([self.api_key, self.supabase_url, self.supabase_key]):
            raise ValueError("Missing required environment variables")
        
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        self.base_url = "https://v1.american-football.api-sports.io"
        self.headers = {
            "x-apisports-key": self.api_key
        }
        
        self.sport_id = None
        self.league_id = None

    def ensure_sport_and_league(self):
        """Ensure NFL sport and league exist in database"""
        # Get or create sport
        sport_response = self.supabase.table("sports").select("*").eq("code", "nfl").execute()
        
        if not sport_response.data:
            sport_response = self.supabase.table("sports").insert({
                "code": "nfl",
                "name": "NFL"
            }).execute()
        
        self.sport_id = sport_response.data[0]["id"]
        
        # Get or create league
        league_response = self.supabase.table("leagues").select("*").eq("code", "nfl").execute()
        
        if not league_response.data:
            league_response = self.supabase.table("leagues").insert({
                "sport_id": self.sport_id,
                "code": "nfl",
                "name": "NFL"
            }).execute()
        
        self.league_id = league_response.data[0]["id"]

    def fetch_teams(self):
        """Fetch NFL teams from API"""
        print("Fetching NFL teams...")
        
        response = requests.get(
            f"{self.base_url}/teams",
            headers=self.headers,
            params={"league": "1"}  # NFL league ID
        )
        
        if response.status_code != 200:
            print(f"Error fetching teams: {response.status_code}")
            return
        
        data = response.json()
        teams = data.get("response", [])
        
        print(f"Found {len(teams)} teams")
        
        for team_data in teams:
            team_id = str(team_data.get("id"))
            team_name = team_data.get("name")
            
            # Check if team exists
            existing = self.supabase.table("teams").select("*").eq("external_id", team_id).execute()
            
            if not existing.data:
                # Insert new team
                self.supabase.table("teams").insert({
                    "league_id": self.league_id,
                    "name": team_name,
                    "short_name": team_name,
                    "logo_url": team_data.get("logo"),
                    "external_id": team_id
                }).execute()
                print(f"  Added team: {team_name}")

    def fetch_games(self, season: int, weeks: str = "1-18"):
        """Fetch NFL games for a season and week range"""
        print(f"Fetching games for season {season}, weeks {weeks}...")
        
        # Parse week range
        if "-" in weeks:
            start_week, end_week = map(int, weeks.split("-"))
            week_list = range(start_week, end_week + 1)
        else:
            week_list = [int(weeks)]
        
        for week in week_list:
            print(f"  Fetching week {week}...")
            
            response = requests.get(
                f"{self.base_url}/games",
                headers=self.headers,
                params={
                    "league": "1",
                    "season": str(season),
                    "week": str(week)
                }
            )
            
            if response.status_code != 200:
                print(f"    Error: {response.status_code}")
                continue
            
            data = response.json()
            games = data.get("response", [])
            
            print(f"    Found {len(games)} games")
            
            for game_data in games:
                self._save_game(game_data, season, week)

    def _save_game(self, game_data: dict, season: int, week: int):
        """Save or update a game in the database"""
        game_id = str(game_data.get("game", {}).get("id"))
        
        # Get team IDs
        home_team_id = str(game_data.get("teams", {}).get("home", {}).get("id"))
        away_team_id = str(game_data.get("teams", {}).get("away", {}).get("id"))
        
        # Find internal team IDs
        home_team = self.supabase.table("teams").select("id").eq("external_id", home_team_id).execute()
        away_team = self.supabase.table("teams").select("id").eq("external_id", away_team_id).execute()
        
        if not home_team.data or not away_team.data:
            print(f"    Skipping game {game_id}: teams not found")
            return
        
        # Parse datetime
        date_str = game_data.get("game", {}).get("date", {}).get("date")
        time_str = game_data.get("game", {}).get("date", {}).get("time")
        
        if date_str and time_str:
            game_datetime = f"{date_str}T{time_str}Z"
        else:
            game_datetime = datetime.now().isoformat()
        
        game_obj = {
            "sport_id": self.sport_id,
            "league_id": self.league_id,
            "home_team_id": home_team.data[0]["id"],
            "away_team_id": away_team.data[0]["id"],
            "game_datetime": game_datetime,
            "season": str(season),
            "week": str(week),
            "venue": game_data.get("game", {}).get("venue", {}).get("name"),
            "status": game_data.get("game", {}).get("status", {}).get("short", "scheduled").lower(),
            "external_id": game_id
        }
        
        # Upsert game
        existing = self.supabase.table("games").select("id").eq("external_id", game_id).execute()
        
        if existing.data:
            self.supabase.table("games").update(game_obj).eq("id", existing.data[0]["id"]).execute()
        else:
            self.supabase.table("games").insert(game_obj).execute()
            print(f"      Added game: {game_id}")

    def sync(self, season: int, weeks: str = "1-18"):
        """Main sync method"""
        print("Starting NFL sync...")
        self.ensure_sport_and_league()
        self.fetch_teams()
        self.fetch_games(season, weeks)
        print("NFL sync completed!")


def main():
    parser = argparse.ArgumentParser(description="Sync NFL data to Supabase")
    parser.add_argument("--season", type=int, default=datetime.now().year, help="NFL season year")
    parser.add_argument("--weeks", type=str, default="1-18", help="Week range (e.g., 1-18 or 5)")
    
    args = parser.parse_args()
    
    try:
        syncer = NFLSync()
        syncer.sync(args.season, args.weeks)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
