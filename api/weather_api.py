from fastapi import APIRouter, HTTPException
import requests

router = APIRouter()

@router.get("/city")
def get_city_weather(city: str):
    try:
        res = requests.get(f"https://wttr.in/{city}?format=j1", timeout=5)
        data = res.json()
        current = data["current_condition"][0]
        return {
            "city": city,
            "temp": current["temp_C"],
            "weather": current["weatherDesc"][0]["value"],
            "humidity": current["humidity"]
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail="天气查询失败，请检查城市名称")
