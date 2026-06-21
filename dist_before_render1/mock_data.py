def get_mock_weather(location):
    """Returns mock weather data based on location."""
    # For testing rainy prioritization, certain locations can trigger rain
    condition = "Rainy" if "London" in location else "Clear"
    forecast = "Bring an umbrella!" if condition == "Rainy" else "Sunny with a light breeze."
    
    return {
        "condition": condition,
        "temperature": "15°C" if condition == "Rainy" else "22°C",
        "forecast": forecast
    }

def get_mock_places(location):
    """Returns a list of mock places based on location."""
    return [
        {"name": f"{location} Central Park", "category": "nature", "cost": "$"},
        {"name": "The Old Oak Bistro", "category": "food", "cost": "$$"},
        {"name": "Artisan Coffee House", "category": "cafe", "cost": "$"},
        {"name": "Grand Library", "category": "culture", "cost": "Free"},
        {"name": "Cinema Paradiso", "category": "entertainment", "cost": "$$"},
        {"name": "Riverside Walk", "category": "nature", "cost": "Free"}
    ]

def get_mock_events(location):
    """Returns mock local events."""
    return [
        {"name": "Local Farmers Market", "time": "10:00 AM"},
        {"name": "Jazz in the Square", "time": "7:00 PM"}
    ]