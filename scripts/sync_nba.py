#!/usr/bin/env python3
"""
NBA Data Sync Script
Fetches NBA games data from balldontlie API and stores in Supabase
"""

import os
import sys
import argparse
import requests
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


class NBASync:
    def __init__(self):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not all([self.supabase_url, self.supabase_key]):
            raise ValueError("Missing required environment variables")
        
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        self.base_url = "https://www.balldontlie.io/api/v1"
        
        self.sport_id = None
        self.league_id = None

    def ensure_sport_and_league(self):
        """Ensure NBA sport and league exist in database"""
        # Get or create sport
        sport_response = self.supabase.table("sports").select("*").eq("code", "nba").execute()
        
        if not sport_response.data:
            sport_response = self.supabase.table("sports").insert({
                "code": "nba",
                "name": "NBA"
            }).execute()
        
        self.sport_id = sport_response.data[0]["id"]
        
        # Get or create league
        league_response = self.supabase.table("leagues").select("*").eq("code", "nba").execute()
        
        if not league_response.data:
            league_response = self.supabase.table("leagues").insert({
                "sport_id": self.sport_id,
                "code": "nba",
                "name": "NBA"
            }).execute()
        
        self.league_id = league_response.data[0]["id"]

    def fetch_teams(self):
        """Fetch NBA teams from API"""
        print("Fetching NBA teams...")
        
        response = requests.get(f"{self.base_url}/teams")
        
        if response.status_code != 200:
            print(f"Error fetching teams: {response.status_code}")
            return
        
        data = response.json()
        teams = data.get("data", [])
        
        print(f"Found {len(teams)} teams")
        
        for team_data in teams:
            team_id = str(team_data.get("id"))
            team_name = team_data.get("full_name")
            team_abbr = team_data.get("abbreviation")
            
            # Check if team exists
            existing = self.supabase.table("teams").select("*").eq("external_id", team_id).execute()
            
            if not existing.data:
                # Insert new team
                self.supabase.table("teams").insert({
                    "league_id": self.league_id,
                    "name": team_name,
                    "short_name": team_abbr,
                    "logo_url": None,
                    "external_id": team_id
                }).execute()
                print(f"  Added team: {team_name}")

    def fetch_games(self, season: int, from_date: str, to_date: str):
        """Fetch NBA games for a season and date range"""
        print(f"Fetching games for season {season} from {from_date} to {to_date}...")
        
        # The API uses dates, not seasons directly
        # We'll query by date range
        page = 1
        per_page = 100
        
        while True:
            response = requests.get(
                f"{self.base_url}/games",
                params={
                    "start_date": from_date,
                    "end_date": to_date,
                    "per_page": per_page,
                    "page": page
                }
            )
            
            if response.status_code != 200:
                print(f"Error: {response.status_code}")
                break
            
            data = response.json()
            games = data.get("data", [])
            
            if not games:
                break
            
            print(f"  Page {page}: Found {len(games)} games")
            
            for game_data in games:
                self._save_game(game_data, season)
            
            # Check if there are more pages
            meta = data.get("meta", {})
            if page >= meta.get("total_pages", 1):
                break
            
            page += 1

    def _save_game(self, game_data: dict, season: int):
        """Save or update a game in the database"""
        game_id = str(game_data.get("id"))
        
        # Get team IDs
        home_team_id = str(game_data.get("home_team", {}).get("id"))
        away_team_id = str(game_data.get("visitor_team", {}).get("id"))
        
        # Find internal team IDs
        home_team = self.supabase.table("teams").select("id").eq("external_id", home_team_id).execute()
        away_team = self.supabase.table("teams").select("id").eq("external_id", away_team_id).execute()
        
        if not home_team.data or not away_team.data:
            return
        
        # Parse datetime
        date_str = game_data.get("date")
        if date_str:
            game_datetime = date_str
        else:
            game_datetime = datetime.now().isoformat()
        
        # Determine status
        status = "finished" if game_data.get("status") == "Final" else "scheduled"
        
        game_obj = {
            "sport_id": self.sport_id,
            "league_id": self.league_id,
            "home_team_id": home_team.data[0]["id"],
            "away_team_id": away_team.data[0]["id"],
            "game_datetime": game_datetime,
            "season": str(season),
            "week": None,
            "venue": None,
            "status": status,
            "external_id": game_id
        }
        
        # Upsert game
        existing = self.supabase.table("games").select("id").eq("external_id", game_id).execute()
        
        if existing.data:
            self.supabase.table("games").update(game_obj).eq("id", existing.data[0]["id"]).execute()
        else:
            self.supabase.table("games").insert(game_obj).execute()

    def sync(self, season: int, from_date: str, to_date: str):
        """Main sync method"""
        print("Starting NBA sync...")
        self.ensure_sport_and_league()
        self.fetch_teams()
        self.fetch_games(season, from_date, to_date)
        print("NBA sync completed!")


def main():
    parser = argparse.ArgumentParser(description="Sync NBA data to Supabase")
    parser.add_argument("--season", type=int, default=datetime.now().year, help="NBA season year")
    parser.add_argument("--from", dest="from_date", type=str, required=True,
                       help="Start date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", type=str, required=True,
                       help="End date (YYYY-MM-DD)")
    
    args = parser.parse_args()
    
    try:
        syncer = NBASync()
        syncer.sync(args.season, args.from_date, args.to_date)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
