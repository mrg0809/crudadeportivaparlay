from PIL import Image, ImageDraw, ImageFont
from typing import List, Optional
import os
from datetime import datetime
import io


class ImageRenderer:
    """Service for rendering sports pick images using Pillow"""

    def __init__(self, templates_path: str = "../assets/templates"):
        self.templates_path = templates_path
        self.output_path = "/tmp/rendered_images"
        os.makedirs(self.output_path, exist_ok=True)

    def _get_font(self, size: int) -> ImageFont.FreeTypeFont:
        """Get font or fallback to default"""
        try:
            # Try to load a common font
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
        except:
            try:
                return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
            except:
                # Fallback to default
                return ImageFont.load_default()

    def _load_template(self, template_name: str) -> Image.Image:
        """Load a template image or create blank if not found"""
        template_path = os.path.join(self.templates_path, template_name)
        if os.path.exists(template_path):
            return Image.open(template_path).convert("RGBA")
        else:
            # Create blank template if file doesn't exist
            return Image.new("RGBA", (1920, 1080), (30, 30, 40, 255))

    def _draw_team_info(self, draw: ImageDraw.Draw, team_name: str, x: int, y: int, 
                        font: ImageFont.FreeTypeFont, color: str = "white"):
        """Draw team information on image"""
        draw.text((x, y), team_name, fill=color, font=font)

    def render_game_image(self, game_data: dict, sport: str) -> str:
        """
        Render game information image
        Returns: path to generated image
        """
        template_name = f"{sport}_game.png"
        img = self._load_template(template_name)
        draw = ImageDraw.Draw(img)

        # Fonts
        title_font = self._get_font(60)
        team_font = self._get_font(80)
        info_font = self._get_font(40)

        # Draw league and date
        league_name = game_data.get("league", "").upper()
        draw.text((100, 80), league_name, fill="#FFD700", font=title_font)

        # Format datetime
        game_time = game_data.get("game_datetime", "")
        if game_time:
            dt = datetime.fromisoformat(game_time.replace("Z", "+00:00"))
            time_str = dt.strftime("%B %d, %Y - %I:%M %p")
            draw.text((100, 160), time_str, fill="white", font=info_font)

        # Draw teams
        home_team = game_data.get("home_team", {}).get("name", "Home Team")
        away_team = game_data.get("away_team", {}).get("name", "Away Team")

        # Away team (top)
        draw.text((960, 350), away_team, fill="white", font=team_font, anchor="mm")
        
        # VS
        draw.text((960, 540), "VS", fill="#FFD700", font=self._get_font(60), anchor="mm")
        
        # Home team (bottom)
        draw.text((960, 730), home_team, fill="white", font=team_font, anchor="mm")

        # Venue
        venue = game_data.get("venue")
        if venue:
            draw.text((100, 980), f"📍 {venue}", fill="#CCCCCC", font=info_font)

        # Save image
        filename = f"game_{game_data.get('id', 'unknown')}_{int(datetime.now().timestamp())}.png"
        output_path = os.path.join(self.output_path, filename)
        img.save(output_path, "PNG")
        
        return output_path

    def render_picks_image(self, game_data: dict, picks: List[dict], sport: str) -> str:
        """
        Render picks image for a specific game
        Returns: path to generated image
        """
        template_name = f"{sport}_picks.png"
        img = self._load_template(template_name)
        draw = ImageDraw.Draw(img)

        # Fonts
        title_font = self._get_font(50)
        team_font = self._get_font(60)
        pick_font = self._get_font(45)

        # Title
        draw.text((960, 80), "PICKS DEL EPISODIO", fill="#FFD700", font=title_font, anchor="mm")

        # Game info
        home_team = game_data.get("home_team", {}).get("name", "Home")
        away_team = game_data.get("away_team", {}).get("name", "Away")
        game_text = f"{away_team} @ {home_team}"
        draw.text((960, 180), game_text, fill="white", font=team_font, anchor="mm")

        # Draw picks
        y_offset = 320
        for pick in picks:
            participant = pick.get("participant_name", "Unknown")
            picked_team = pick.get("picked_team_name", "N/A")
            
            # Participant name
            draw.text((200, y_offset), participant, fill="white", font=pick_font)
            
            # Arrow
            draw.text((750, y_offset), "→", fill="#FFD700", font=pick_font)
            
            # Picked team
            draw.text((850, y_offset), picked_team, fill="#4CAF50", font=pick_font)
            
            y_offset += 120

        # Save image
        filename = f"picks_{game_data.get('id', 'unknown')}_{int(datetime.now().timestamp())}.png"
        output_path = os.path.join(self.output_path, filename)
        img.save(output_path, "PNG")
        
        return output_path

    def render_stats_image(self, stats: List[dict]) -> str:
        """
        Render statistics image
        Returns: path to generated image
        """
        img = self._load_template("stats_template.png")
        draw = ImageDraw.Draw(img)

        # Fonts
        title_font = self._get_font(70)
        header_font = self._get_font(45)
        stats_font = self._get_font(50)

        # Title
        draw.text((960, 100), "ESTADÍSTICAS DEL PODCAST", fill="#FFD700", font=title_font, anchor="mm")

        # Table headers
        y_offset = 250
        draw.text((200, y_offset), "PARTICIPANTE", fill="white", font=header_font)
        draw.text((800, y_offset), "ACIERTOS", fill="white", font=header_font)
        draw.text((1100, y_offset), "TOTAL", fill="white", font=header_font)
        draw.text((1400, y_offset), "PRECISIÓN", fill="white", font=header_font)

        # Draw line under headers
        draw.line([(150, y_offset + 60), (1770, y_offset + 60)], fill="#FFD700", width=3)

        # Stats rows
        y_offset = 340
        for stat in stats:
            name = stat.get("participant_name", "Unknown")
            correct = stat.get("correct_picks", 0)
            total = stat.get("total_picks", 0)
            accuracy = stat.get("accuracy_percentage", 0.0)

            # Determine color based on accuracy
            if accuracy >= 70:
                color = "#4CAF50"  # Green
            elif accuracy >= 50:
                color = "#FFC107"  # Yellow
            else:
                color = "#F44336"  # Red

            draw.text((200, y_offset), name, fill="white", font=stats_font)
            draw.text((850, y_offset), str(correct), fill=color, font=stats_font)
            draw.text((1150, y_offset), str(total), fill="white", font=stats_font)
            draw.text((1450, y_offset), f"{accuracy:.1f}%", fill=color, font=stats_font)

            y_offset += 100

        # Save image
        filename = f"stats_{int(datetime.now().timestamp())}.png"
        output_path = os.path.join(self.output_path, filename)
        img.save(output_path, "PNG")
        
        return output_path

    def get_image_bytes(self, image_path: str) -> bytes:
        """Read image file and return bytes"""
        with open(image_path, "rb") as f:
            return f.read()
