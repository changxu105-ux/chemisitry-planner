"""
Mock data for locations, weather, and events.
"""

MOCK_PLACES = [
    {"id": 1, "name": "Cozy Corner Cafe", "type": "food", "vibe": "relaxed", "location": "London Downtown", "price": 20, "is_outdoor": False},
    {"id": 2, "name": "Modern Art Gallery", "type": "art", "vibe": "cultural", "location": "London Midtown", "price": 30, "is_outdoor": False},
    {"id": 3, "name": "Greenwich Park", "type": "walking", "vibe": "romantic", "location": "London Greenwich", "price": 0, "is_outdoor": True},
    {"id": 4, "name": "Neon Arcade", "type": "sports", "vibe": "playful", "location": "London Downtown", "price": 25, "is_outdoor": False},
    {"id": 5, "name": "Skyline Bistro", "type": "food", "vibe": "romantic", "location": "New York", "price": 50, "is_outdoor": False},
    {"id": 6, "name": "Central Park Path", "type": "walking", "vibe": "relaxed", "location": "New York", "price": 0, "is_outdoor": True},
]

MOCK_EVENTS = [
    {"id": 101, "title": "Jazz in the Park", "type": "music", "vibe": "romantic", "location": "London Greenwich", "is_outdoor": True},
    {"id": 102, "title": "Street Food Market", "type": "markets", "vibe": "playful", "location": "London Midtown", "is_outdoor": True},
    {"id": 103, "title": "Broadway Night", "type": "art", "vibe": "cultural", "location": "New York", "is_outdoor": False},
]

def get_mock_weather(location, date):
    """
    Returns a mock WeatherCondition. 
    Simulates rainy weather for specific keywords to test :AdditionalFunctionality:.
    """
    if "london" in location.lower() or "rain" in date.lower():
        return "Rainy"
    return "Clear Sky"