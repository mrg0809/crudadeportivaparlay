from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.models.schemas import (
    GameRenderRequest, 
    PicksRenderRequest, 
    StatsRenderRequest
)
from app.services.image_service import ImageRenderer
from app.database import get_db
import os

router = APIRouter(prefix="/render", tags=["render"])
image_renderer = ImageRenderer()


@router.post("/game")
async def render_game(request: GameRenderRequest):
    """
    Render a game information image
    """
    try:
        db = get_db()
        
        # Fetch game data from Supabase
        game_response = db.table("games").select(
            "*, sport:sports(name, code), league:leagues(name, code), "
            "home_team:teams!games_home_team_id_fkey(id, name, short_name, logo_url), "
            "away_team:teams!games_away_team_id_fkey(id, name, short_name, logo_url)"
        ).eq("id", request.game_id).execute()

        if not game_response.data:
            raise HTTPException(status_code=404, detail="Game not found")

        game_data = game_response.data[0]
        
        # Render image
        image_path = image_renderer.render_game_image(game_data, request.sport)
        
        return FileResponse(
            image_path,
            media_type="image/png",
            filename=os.path.basename(image_path)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/picks")
async def render_picks(request: PicksRenderRequest):
    """
    Render picks image for a specific game in an episode
    """
    try:
        db = get_db()
        
        # Fetch game data
        game_response = db.table("games").select(
            "*, home_team:teams!games_home_team_id_fkey(id, name, short_name), "
            "away_team:teams!games_away_team_id_fkey(id, name, short_name)"
        ).eq("id", request.game_id).execute()

        if not game_response.data:
            raise HTTPException(status_code=404, detail="Game not found")

        game_data = game_response.data[0]

        # Fetch picks for this game in the episode
        picks_response = db.table("predictions").select(
            "*, participant:participants(name), "
            "picked_team:teams!predictions_picked_team_id_fkey(id, name, short_name)"
        ).eq("episode_id", request.episode_id).eq("game_id", request.game_id).execute()

        picks = []
        for pick in picks_response.data:
            picks.append({
                "participant_name": pick["participant"]["name"],
                "picked_team_id": pick["picked_team_id"],
                "picked_team_name": pick["picked_team"]["name"]
            })

        # Render image
        image_path = image_renderer.render_picks_image(game_data, picks, request.sport)
        
        return FileResponse(
            image_path,
            media_type="image/png",
            filename=os.path.basename(image_path)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stats")
async def render_stats(request: StatsRenderRequest):
    """
    Render statistics image for an episode
    """
    try:
        db = get_db()
        
        # Fetch all predictions for the episode
        predictions_response = db.table("predictions").select(
            "*, participant:participants(id, name), "
            "game:games(id), result:results!results_game_id_fkey(winner_team_id)"
        ).eq("episode_id", request.episode_id).execute()

        # Calculate stats per participant
        participant_stats = {}
        
        for pred in predictions_response.data:
            participant_id = pred["participant"]["id"]
            participant_name = pred["participant"]["name"]
            
            if participant_id not in participant_stats:
                participant_stats[participant_id] = {
                    "participant_name": participant_name,
                    "correct_picks": 0,
                    "total_picks": 0
                }
            
            participant_stats[participant_id]["total_picks"] += 1
            
            # Check if pick was correct
            if pred.get("result") and pred["result"].get("winner_team_id"):
                if pred["picked_team_id"] == pred["result"]["winner_team_id"]:
                    participant_stats[participant_id]["correct_picks"] += 1

        # Calculate accuracy
        stats = []
        for participant_id, stat in participant_stats.items():
            total = stat["total_picks"]
            correct = stat["correct_picks"]
            accuracy = (correct / total * 100) if total > 0 else 0.0
            
            stats.append({
                "participant_name": stat["participant_name"],
                "correct_picks": correct,
                "total_picks": total,
                "accuracy_percentage": accuracy
            })

        # Sort by accuracy
        stats.sort(key=lambda x: x["accuracy_percentage"], reverse=True)

        # Render image
        image_path = image_renderer.render_stats_image(stats)
        
        return FileResponse(
            image_path,
            media_type="image/png",
            filename=os.path.basename(image_path)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
