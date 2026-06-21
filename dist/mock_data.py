"""
Mock data for locations, weather, and events to be used by the recommendation engine.
"""

MOCK_WEATHER = {
    "London": {"condition": "Cloudy", "temp": 18},
    "New York": {"condition": "Sunny", "temp": 25},
    "Tokyo": {"condition": "Rainy", "temp": 22},
    "Seattle": {"condition": "Rainy", "temp": 15},
    "Default": {"condition": "Clear", "temp": 20}
}

MOCK_PLACES = [
    {"name": "Cozy Corner Cafe", "type": "food", "vibe": "relaxed", "location": "London", "indoor": True},
    {"name": "Modern Art Gallery", "type": "art", "vibe": "cultural", "location": "London", "indoor": True},
    {"name": "Riverside Path", "type": "walking", "vibe": "romantic", "location": "London", "indoor": False},
    {"name": "The Underground Jazz Club", "type": "music", "vibe": "romantic", "location": "London", "indoor": True},
    {"name": "Skyline Cinema", "type": "cinema", "vibe": "playful", "location": "London", "indoor": True},
    {"name": "The High Volume Arena", "type": "music", "vibe": "loud-music", "location": "London", "indoor": True},
]

MOCK_EVENTS = [
    {"name": "Jazz in the Park", "type": "music", "location": "London", "vibe": "romantic", "indoor": False},
    {"name": "Street Food Market", "type": "food", "location": "London", "vibe": "relaxed", "indoor": False},
    {"name": "Indie Film Fest", "type": "cinema", "location": "London", "vibe": "cultural", "indoor": True},
    {"name": "Rooftop Yoga session", "type": "sports", "location": "New York", "vibe": "active", "indoor": False},
]