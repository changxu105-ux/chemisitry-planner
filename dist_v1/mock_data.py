# Mock data for demonstration and future API integration
MOCK_LOCATIONS = ["San Francisco", "London", "New York", "Tokyo", "Berlin"]

MOCK_INTENTIONS = [
    "First Date", "Anniversary", "Casual Catch-up", 
    "Surprise Date", "Reconnecting", "Trying Something New"
]

MOCK_VIBES = [
    "Playful", "Romantic", "Relaxed", "Adventurous", 
    "Cozy", "Cultural", "Active", "Low-pressure"
]

MOCK_INTERESTS = [
    "Food", "Art", "Music", "Walking", "Books", 
    "Sports", "Learning", "Cinema", "Dancing", "Markets"
]

MOCK_TRAVEL_PREFS = [
    "Walkable only", "Short Uber/Taxi", "Public Transport", "Doesn't matter"
]

MOCK_RELATIONSHIP_STAGES = [
    "Just met", "A few dates in", "Exclusive / Dating", "Long-term partner", "Married"
]

MOCK_ACTIVITY_LEVELS = [
    "Low (Sitting, chatting)", "Medium (Walking, browsing)", "High (Active, moving)"
]

MOCK_DIETARY_PREFS = [
    "No restrictions", "Vegetarian", "Vegan", "Gluten-Free", "Halal", "Kosher"
]

MOCK_WEATHER_CONDITIONS = [
    "Sunny", "Cloudy", "Rainy", "Stormy", "Clear"
]

def get_mock_weather(location: str) -> str:
    """Simulates fetching weather for a location."""
    # Deterministic mock weather based on location name length for demo consistency
    idx = len(location) % len(MOCK_WEATHER_CONDITIONS)
    return MOCK_WEATHER_CONDITIONS[idx]

def get_nearby_places(location: str) -> list:
    """Simulates fetching places based on location."""
    return [p for p in MOCK_PLACES if p['location'] == location]

def get_local_events(location: str) -> list:
    """Simulates fetching events based on location."""
    return [e for e in MOCK_EVENTS if e['location'] == location]

# Mock Places for discovery
MOCK_PLACES = [
    {"name": "The Quiet Nook Library", "location": "San Francisco", "rating": 4.8, "address": "123 Market St", "tags": ["Books", "Cozy"]},
    {"name": "Golden Gate Overlook", "location": "San Francisco", "rating": 4.9, "address": "Langdon Ct", "tags": ["Walking", "Romantic"]},
    {"name": "Central Park Boathouse", "location": "New York", "rating": 4.6, "address": "E 72nd St", "tags": ["Romantic", "Food"]},
    {"name": "Brooklyn Bridge Path", "location": "New York", "rating": 4.7, "address": "Brooklyn Bridge", "tags": ["Walking", "Active"]},
    {"name": "Shibuya Sky", "location": "Tokyo", "rating": 4.9, "address": "Shibuya City", "tags": ["Cultural", "Romantic"]},
    {"name": "Temple of Hera", "location": "Berlin", "rating": 4.5, "address": "Museum Island", "tags": ["Art", "History"]}
]

# Mock Events
MOCK_EVENTS = [
    {"title": "Jazz in the Park", "location": "San Francisco", "time": "7:00 PM", "venue": "Dolores Park", "description": "Free evening jazz session."},
    {"title": "Indie Film Festival", "location": "New York", "time": "6:30 PM", "venue": "Angelika Film Center", "description": "Short films from local directors."},
    {"title": "Sake Tasting Night", "location": "Tokyo", "time": "8:00 PM", "venue": "Akihabara Hall", "description": "Discover premium regional sakes."},
    {"title": "Techno Warehouse Party", "location": "Berlin", "time": "11:00 PM", "venue": "Berghain area", "description": "Late night beats."},
    {"title": "Flower Market Morning", "location": "London", "time": "9:00 AM", "venue": "Columbia Road", "description": "Sunday morning blooms."}
]

# Mock Activities for Plan Generation
MOCK_ACTIVITIES = [
    {"name": "The Golden Grill", "category": "Food", "vibe": "Romantic", "cost": 60, "desc": "Intimate steakhouse with candlelight."},
    {"name": "Neon Arcade", "category": "Playful", "vibe": "Playful", "cost": 20, "desc": "Retro games and fun vibes."},
    {"name": "City Botanical Garden", "category": "Walking", "vibe": "Relaxed", "cost": 0, "desc": "Peaceful stroll through rare flora."},
    {"name": "Modern Art Hub", "category": "Art", "vibe": "Cultural", "cost": 15, "desc": "Cutting-edge contemporary exhibits."},
    {"name": "High-Altitude Trek", "category": "Sports", "vibe": "Adventurous", "cost": 0, "desc": "Challenging trail with a view."},
    {"name": "Jazz Corner", "category": "Music", "vibe": "Cozy", "cost": 30, "desc": "Smooth tunes in a basement lounge."},
    {"name": "Skyline Cinema", "category": "Cinema", "vibe": "Romantic", "cost": 25, "desc": "Outdoor movies under the stars."},
    {"name": "Riverside Market", "category": "Markets", "vibe": "Relaxed", "cost": 10, "desc": "Artisan crafts and street food."},
    {"name": "The Library Bar", "category": "Books", "vibe": "Cozy", "cost": 40, "desc": "Sip cocktails surrounded by classics."},
    {"name": "Salsa Central", "category": "Dancing", "vibe": "Active", "cost": 15, "desc": "Upbeat dance floor with lessons."}
]