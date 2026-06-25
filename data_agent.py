from dotenv import load_dotenv
import os
import requests


load_dotenv()
API_KEY = os.getenv("APIFOOTBALL_KEY")

BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {
    "x-apisports-key": API_KEY
}


LEAGUE_ID = 1
SEASON = 2022


def get_team_id(team_name):
   
    response = requests.get(
        f"{BASE_URL}/teams",
        headers=HEADERS,
        params={"search": team_name}
    )
    
    teams = response.json().get("response", [])
    
    if not teams:
        return None
    
    return teams[0]["team"]["id"]
def get_team_matches(team_id):
    
    response = requests.get(
        f"{BASE_URL}/fixtures",
        headers=HEADERS,
        params={
            "league": LEAGUE_ID,
            "season": SEASON,
            "team": team_id
        }
    )
    
    fixtures = response.json().get("response", [])
    matches = []
    
    for fixture in fixtures:
        home = fixture["teams"]["home"]
        away = fixture["teams"]["away"]
        home_goals = fixture["goals"]["home"]
        away_goals = fixture["goals"]["away"]
        
        
        is_home = (home["id"] == team_id)
        
        
        if is_home:
            opponent = away["name"]
            scored = home_goals
            conceded = away_goals
            venue = "Home"
        else:
            opponent = home["name"]
            scored = away_goals
            conceded = home_goals
            venue = "Away"
        
        
        if scored > conceded:
            result = "W"
        elif scored < conceded:
            result = "L"
        else:
            result = "D"
        
        matches.append({
            "date": fixture["fixture"]["date"][:10],
            "opponent": opponent,
            "venue": venue,
            "scored": scored,
            "conceded": conceded,
            "result": result
        })
    
    return matches
def collect_match_data(team_a_name, team_b_name, max_retries=2):
   
    team_a_id = get_team_id(team_a_name)
    team_b_id = get_team_id(team_b_name)
    
    if team_a_id is None:
        return {"error": f"'{team_a_name}' takımı bulunamadı. İsmi kontrol edin."}
    if team_b_id is None:
        return {"error": f"'{team_b_name}' takımı bulunamadı. İsmi kontrol edin."}
    
    attempt = 0
    team_a_matches = []
    team_b_matches = []
    
    while attempt <= max_retries:
        team_a_matches = get_team_matches(team_a_id)
        team_b_matches = get_team_matches(team_b_id)
        
        if len(team_a_matches) >= 3 and len(team_b_matches) >= 3:
            break  
        
        attempt += 1
    
    if len(team_a_matches) < 3 or len(team_b_matches) < 3:
        return {
            "error": f"Yetersiz veri. {team_a_name}: {len(team_a_matches)} maç, "
                     f"{team_b_name}: {len(team_b_matches)} maç. "
                     f"Bu takımların 2022 Dünya Kupası'nda yeterli maçı yok."
        }
    
  
    return {
        "team_a": {
            "name": team_a_name,
            "matches": team_a_matches
        },
        "team_b": {
            "name": team_b_name,
            "matches": team_b_matches
        }
    }
