# Template Images

This directory contains template images used for rendering sports picks.

## Required Templates

The following template images should be created (1920x1080 PNG):

- `nfl_game.png` - Template for NFL games
- `soccer_game.png` - Template for soccer games  
- `nba_game.png` - Template for NBA games
- `mlb_game.png` - Template for MLB games
- `nfl_picks.png` - Template for NFL picks
- `soccer_picks.png` - Template for soccer picks
- `nba_picks.png` - Template for NBA picks
- `mlb_picks.png` - Template for MLB picks
- `stats_template.png` - Template for statistics display

## Design Guidelines

- Resolution: 1920x1080 pixels
- Format: PNG with transparency support
- Leave space for:
  - Team names and logos
  - Date and time information
  - Participant names and picks
  - Venue information

## Creating Templates

1. Design templates in Photoshop, Figma, or similar tools
2. Export as PNG at 1920x1080
3. Place files in this directory
4. The backend will overlay text and data on these templates

If template files don't exist, the backend will generate images with a dark background.
