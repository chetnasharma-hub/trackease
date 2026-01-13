import requests
import math
from django.conf import settings

ORS_MATRIX_URL = "https://api.openrouteservice.org/v2/matrix/driving-car"

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2 +
        math.cos(math.radians(lat1)) *
        math.cos(math.radians(lat2)) *
        math.sin(dlon / 2) ** 2
    )
    return R * (2 * math.asin(math.sqrt(a)))

def get_distance_km(from_state, to_state):
    headers = {
        "Authorization": settings.OPENROUTE_API_KEY,
        "Content-Type": "application/json",
    }

    payload = {
        "locations": [
            [from_state.longitude, from_state.latitude],
            [to_state.longitude, to_state.latitude]
        ],
        "metrics": ["distance"]
    }

    response = requests.post(ORS_MATRIX_URL, json=payload, headers=headers)
    data = response.json()

    distance = data["distances"][0][1]

    if distance is None:
        return round(
            haversine(
                from_state.latitude,
                from_state.longitude,
                to_state.latitude,
                to_state.longitude
            ),
            2
        )

    return round(distance / 1000, 2)
