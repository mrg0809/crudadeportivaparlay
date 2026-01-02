#!/usr/bin/env python3
"""
Soccer Data Sync Script
Fetches soccer games data from API-Football and stores in Supabase
"""

import os
import sys
import argparse
import requests
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


class SoccerSync:
    def __init__(self):
        self.api_key = os.getenv("API_FOOTBALL_KEY")
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not all([self.api_key, self.supabase_url, self.supabase_key]):
            raise ValueError("Missing required environment variables")
        
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        self.base_url = "https://v3.football.api-sports.io"
        self.headers = {
            "x-apisports-key": self.api_key
        }
        
        self.sport_id = None
        
        # League mappings (league_id: code)
        self.league_map = {
            "262": "liga_mx",      # Liga MX
            "39": "premier",        # Premier League
            "140": "la_liga",       # La Liga
            "78": "bundesliga",     # Bundesliga
            "135": "serie_a",       # Serie A
            "2": "champions",       # UEFA Champions League
            "3": "europa"           # UEFA Europa League
        }

    def ensure_sport(self):
        """Ensure soccer sport exists in database"""
        sport_response = self.supabase.table("sports").select("*").eq("code", "soccer").execute()
        
        if not sport_response.data:
            sport_response = self.supabase.table("sports").insert({
                "code": "soccer",
                "name": "Fútbol"
            }).execute()
        
        self.sport_id = sport_response.data[0]["id"]

    def ensure_league(self, league_id: str, league_name: str):
        """Ensure league exists in database"""
        league_code = self.league_map.get(league_id, f"league_{league_id}")
        
        league_response = self.supabase.table("leagues").select("*").eq("code", league_code).execute()
        
        if not league_response.data:
            league_response = self.supabase.table("leagues").insert({
                "sport_id": self.sport_id,
                "code": league_code,
                "name": league_name
            }).execute()
        
        return league_response.data[0]["id"]

    def fetch_fixtures(self, leagues: list, from_date: str, to_date: str):
        """Fetch soccer fixtures for specified leagues and date range"""
        print(f"Fetching fixtures from {from_date} to {to_date}...")
        
        for league_id in leagues:
            print(f"  Fetching league {league_id}...")
            
            response = requests.get(
                f"{self.base_url}/fixtures",
                headers=self.headers,
                params={
                    "league": league_id,
                    "from": from_date,
                    "to": to_date
                }
            )
            
            if response.status_code != 200:
                print(f"    Error: {response.status_code}")
                continue
            
            data = response.json()
            fixtures = data.get("response", [])
            
            print(f"    Found {len(fixtures)} fixtures")
            
            for fixture_data in fixtures:
                self._save_fixture(fixture_data)

    def _save_fixture(self, fixture_data: dict):
        """Save or update a fixture in the database"""
        fixture_id = str(fixture_data.get("fixture", {}).get("id"))
        league_data = fixture_data.get("league", {})
        league_id = str(league_data.get("id"))
        league_name = league_data.get("name")
        
        # Ensure league exists
        internal_league_id = self.ensure_league(league_id, league_name)
        
        # Get or create teams
        home_team_data = fixture_data.get("teams", {}).get("home", {})
        away_team_data = fixture_data.get("teams", {}).get("away", {})
        
        home_team_id = self._get_or_create_team(home_team_data, internal_league_id)
        away_team_id = self._get_or_create_team(away_team_data, internal_league_id)
        
        # Parse datetime
        game_datetime = fixture_data.get("fixture", {}).get("date", datetime.now().isoformat())
        
        # Map status
        status_map = {
            "NS": "scheduled",
            "TBD": "scheduled",
            "FT": "finished",
            "AET": "finished",
            "PEN": "finished",
            "LIVE": "in_progress",
            "1H": "in_progress",
            "2H": "in_progress"
        }
        
        fixture_status = fixture_data.get("fixture", {}).get("status", {}).get("short", "NS")
        status = status_map.get(fixture_status, "scheduled")
        
        game_obj = {
            "sport_id": self.sport_id,
            "league_id": internal_league_id,
            "home_team_id": home_team_id,
            "away_team_id": away_team_id,
            "game_datetime": game_datetime,
            "season": str(league_data.get("season", "")),
            "week": str(league_data.get("round", "")),
            "venue": fixture_data.get("fixture", {}).get("venue", {}).get("name"),
            "status": status,
            "external_id": fixture_id
        }
        
        # Upsert fixture
        existing = self.supabase.table("games").select("id").eq("external_id", fixture_id).execute()
        
        if existing.data:
            self.supabase.table("games").update(game_obj).eq("id", existing.data[0]["id"]).execute()
        else:
            self.supabase.table("games").insert(game_obj).execute()
            print(f"      Added fixture: {fixture_id}")

    def _get_or_create_team(self, team_data: dict, league_id: str) -> str:
        """Get or create a team in the database"""
        team_external_id = str(team_data.get("id"))
        team_name = team_data.get("name")
        
        # Check if team exists
        existing = self.supabase.table("teams").select("id").eq("external_id", team_external_id).execute()
        
        if existing.data:
            return existing.data[0]["id"]
        
        # Create team
        team_obj = {
            "league_id": league_id,
            "name": team_name,
            "short_name": team_name[:50],
            "logo_url": team_data.get("logo"),
            "external_id": team_external_id
        }
        
        result = self.supabase.table("teams").insert(team_obj).execute()
        return result.data[0]["id"]

    def sync(self, leagues: str, from_date: str, to_date: str):
        """Main sync method"""
        print("Starting Soccer sync...")
        self.ensure_sport()
        
        # Parse leagues
        league_ids = []
        for league_code in leagues.split(","):
            league_code = league_code.strip()
            # Find league ID by code
            for lid, lcode in self.league_map.items():
                if lcode == league_code:
                    league_ids.append(lid)
                    break
        
        if not league_ids:
            print("No valid leagues specified")
            return
        
        self.fetch_fixtures(league_ids, from_date, to_date)
        print("Soccer sync completed!")


def main():
    parser = argparse.ArgumentParser(description="Sync Soccer data to Supabase")
    parser.add_argument("--leagues", type=str, default="liga_mx,premier", 
                       help="Comma-separated league codes")
    parser.add_argument("--from", dest="from_date", type=str, required=True,
                       help="Start date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", type=str, required=True,
                       help="End date (YYYY-MM-DD)")
    
    args = parser.parse_args()
    
    try:
        syncer = SoccerSync()
        syncer.sync(args.leagues, args.from_date, args.to_date)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
