from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import requests
import difflib
import re
import json

app = Flask(__name__)
CORS(app)

API_KEY = "03c7bc1b4a3fe84140263b5c6ad4322a"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

# Common city names for spelling correction
COMMON_CITIES = [
    "New York", "London", "Paris", "Tokyo", "Sydney", "Berlin", "Rome", "Madrid", "Moscow", "Beijing",
    "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas",
    "San Jose", "Austin", "Jacksonville", "Fort Worth", "Columbus", "Charlotte", "San Francisco",
    "Indianapolis", "Seattle", "Denver", "Washington", "Boston", "El Paso", "Nashville", "Detroit",
    "Oklahoma City", "Portland", "Las Vegas", "Memphis", "Louisville", "Baltimore", "Milwaukee",
    "Albuquerque", "Tucson", "Fresno", "Sacramento", "Mesa", "Kansas City", "Atlanta", "Long Beach",
    "Colorado Springs", "Raleigh", "Miami", "Virginia Beach", "Omaha", "Oakland", "Minneapolis",
    "Tulsa", "Arlington", "Tampa", "New Orleans", "Wichita", "Cleveland", "Bakersfield", "Aurora",
    "Anaheim", "Honolulu", "Santa Ana", "Corpus Christi", "Riverside", "Lexington", "Stockton",
    "Henderson", "Saint Paul", "St. Louis", "Milwaukee", "Baltimore", "Boston", "Seattle", "Denver",
    "Las Vegas", "Nashville", "Portland", "Oklahoma City", "Memphis", "Louisville", "Baltimore",
    "Milwaukee", "Albuquerque", "Tucson", "Fresno", "Sacramento", "Mesa", "Kansas City", "Atlanta",
    "Long Beach", "Colorado Springs", "Raleigh", "Miami", "Virginia Beach", "Omaha", "Oakland",
    "Minneapolis", "Tulsa", "Arlington", "Tampa", "New Orleans", "Wichita", "Cleveland", "Bakersfield",
    "Aurora", "Anaheim", "Honolulu", "Santa Ana", "Corpus Christi", "Riverside", "Lexington", "Stockton",
    "Henderson", "Saint Paul", "St. Louis", "Milwaukee", "Baltimore", "Boston", "Seattle", "Denver"
]

def correct_spelling(text):
    """Correct spelling mistakes in city names using fuzzy matching"""
    words = text.split()
    corrected_words = []
    
    for word in words:
        # Find the best match from common cities
        best_match = difflib.get_close_matches(word, COMMON_CITIES, n=1, cutoff=0.6)
        if best_match:
            corrected_words.append(best_match[0])
        else:
            corrected_words.append(word)
    
    return ' '.join(corrected_words)

def detect_location_intent(text):
    """Detect if user is asking for current location weather"""
    location_keywords = [
        'current location', 'my location', 'here', 'current', 'my current', 
        'where i am', 'my city', 'local weather', 'current weather'
    ]
    
    text_lower = text.lower()
    for keyword in location_keywords:
        if keyword in text_lower:
            return True
    return False

def detect_recommendation_intent(text):
    """Detect if user is asking for recommendations or advice"""
    recommendation_keywords = [
        'recommendation', 'recommendations', 'advice', 'advise', 'suggest', 'suggestion',
        'what should i wear', 'what to wear', 'clothing advice', 'dress advice',
        'tips', 'tip', 'help', 'guidance', 'what do you suggest', 'any advice',
        'what would you recommend', 'recommend me', 'give me advice'
    ]
    
    text_lower = text.lower()
    for keyword in recommendation_keywords:
        if keyword in text_lower:
            return True
    return False

def get_weather_recommendations(weather_data):
    """Generate weather-based recommendations and advice"""
    temp = weather_data['main']['temp'] - 273.15  # Convert to Celsius
    weather_desc = weather_data['weather'][0]['description'].lower()
    humidity = weather_data['main']['humidity']
    wind_speed = weather_data['wind']['speed']
    
    recommendations = []
    
    # Temperature-based recommendations
    if temp < 0:
        recommendations.append("🥶 It's freezing! Bundle up with warm layers, gloves, and a hat.")
    elif temp < 10:
        recommendations.append("🧥 It's quite cold. Wear a warm jacket and consider thermal layers.")
    elif temp < 20:
        recommendations.append("👕 Cool weather - a light jacket or sweater would be perfect.")
    elif temp < 30:
        recommendations.append("👔 Pleasant temperature - light clothing should be comfortable.")
    else:
        recommendations.append("🔥 It's hot! Stay hydrated and wear light, breathable clothing.")
    
    # Weather condition recommendations
    if 'rain' in weather_desc or 'drizzle' in weather_desc:
        recommendations.append("☔ Don't forget an umbrella or raincoat!")
    elif 'snow' in weather_desc:
        recommendations.append("❄️ Snowy conditions - be careful on roads and wear waterproof boots.")
    elif 'cloud' in weather_desc:
        recommendations.append("☁️ Cloudy skies - good for outdoor activities without sun protection.")
    elif 'clear' in weather_desc or 'sunny' in weather_desc:
        recommendations.append("☀️ Clear skies - perfect for outdoor activities! Don't forget sunscreen.")
    elif 'storm' in weather_desc or 'thunder' in weather_desc:
        recommendations.append("⛈️ Stormy weather - stay indoors if possible and avoid outdoor activities.")
    
    # Humidity recommendations
    if humidity > 80:
        recommendations.append("💧 High humidity - it might feel warmer than the actual temperature.")
    elif humidity < 30:
        recommendations.append("🏜️ Low humidity - stay hydrated and use moisturizer.")
    
    # Wind recommendations
    if wind_speed > 10:
        recommendations.append("💨 Strong winds - be careful with umbrellas and loose items.")
    elif wind_speed > 5:
        recommendations.append("🌬️ Breezy conditions - might feel cooler than the actual temperature.")
    
    return recommendations

def parse_weather_query(text):
    """Parse natural language queries for weather information"""
    # Check for current location intent
    if detect_location_intent(text):
        return {"type": "current_location", "query": text}
    
    # Check for recommendation intent
    if detect_recommendation_intent(text):
        return {"type": "recommendation", "query": text}
    
    # Extract city name from various patterns
    patterns = [
        r"weather in (.+)",
        r"weather for (.+)",
        r"weather at (.+)",
        r"temperature in (.+)",
        r"temperature for (.+)",
        r"temperature at (.+)",
        r"how is weather in (.+)",
        r"how is weather for (.+)",
        r"how is weather at (.+)",
        r"what's the weather in (.+)",
        r"what's the weather for (.+)",
        r"what's the weather at (.+)",
        r"weather (.+)",
        r"(.+) weather"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            city = match.group(1).strip()
            return {"type": "city", "query": city}
    
    # If no pattern matches, treat the whole text as city name
    return {"type": "city", "query": text}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Weather Chatbot</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }

        .container {
            width: 100%;
            max-width: 600px;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
            display: flex;
            flex-direction: column;
            height: 700px;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 25px;
            text-align: center;
            color: white;
        }

        .header h1 {
            font-size: 28px;
            margin-bottom: 5px;
        }

        .header p {
            font-size: 14px;
            opacity: 0.9;
        }

        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f5f5f5;
        }

        .message {
            margin-bottom: 15px;
            animation: slideIn 0.3s ease;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .message.bot {
            text-align: left;
        }

        .message.user {
            text-align: right;
        }

        .message-content {
            display: inline-block;
            padding: 12px 18px;
            border-radius: 18px;
            max-width: 80%;
            word-wrap: break-word;
        }

        .message.bot .message-content {
            background: white;
            color: #333;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
        }

        .message.user .message-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .message-label {
            font-size: 12px;
            margin-bottom: 5px;
            font-weight: bold;
            opacity: 0.7;
        }

        .weather-info {
            background: #f9f9f9;
            border-left: 4px solid #667eea;
            padding: 10px;
            margin-top: 8px;
            border-radius: 5px;
        }

        .weather-info div {
            margin: 5px 0;
        }

        .error-message {
            color: #e74c3c;
            font-weight: bold;
        }

        .input-container {
            padding: 20px;
            background: white;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 10px;
        }

        #cityInput {
            flex: 1;
            padding: 12px 18px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 15px;
            outline: none;
            transition: border-color 0.3s;
        }

        #cityInput:focus {
            border-color: #667eea;
        }

        #searchBtn {
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            font-size: 15px;
            font-weight: bold;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        #searchBtn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }

        #searchBtn:active {
            transform: translateY(0);
        }

        #searchBtn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .loading {
            display: inline-block;
            width: 12px;
            height: 12px;
            border: 2px solid #f3f3f3;
            border-top: 2px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .chat-container::-webkit-scrollbar {
            width: 6px;
        }

        .chat-container::-webkit-scrollbar-track {
            background: #f1f1f1;
        }

        .chat-container::-webkit-scrollbar-thumb {
            background: #667eea;
            border-radius: 3px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌤️ Weather Chatbot</h1>
            <p>Get real-time weather information for any city</p>
        </div>
        
        <div class="chat-container" id="chatContainer">
            <div class="message bot">
                <div class="message-label">🤖 Bot</div>
                <div class="message-content">
                    Welcome! 👋 I can show you local time & weather for any city. <br><br>
                    <strong>Features:</strong><br>
                    • 🔤 Spelling correction - I'll fix typos in city names<br>
                    • 📍 Current location - Try "current location", "here", or "my location" (requires location permission)<br>
                    • 💡 Smart advice - I remember your last weather query for advice!<br>
                    • 🗣️ Natural language - Ask "weather in London" or "temperature for Paris"<br><br>
                    <strong>Try this flow:</strong><br>
                    1. "Karachi" → Shows weather<br>
                    2. "advice" → Shows advice for Karachi<br>
                    3. "Lahore" → Shows Lahore weather<br>
                    4. "advice" → Shows advice for Lahore<br><br>
                    <strong>Or specific requests:</strong><br>
                    • "recommendations for London" - Weather + advice<br>
                    • "advice for Paris" - Get clothing tips<br><br>
                    Just type below and press Enter or click the button!
                </div>
            </div>
        </div>
        
        <div class="input-container">
            <input type="text" id="cityInput" placeholder="Try: 'Karachi', 'advice', 'current location', 'recommendations for London'..." />
            <button id="searchBtn">Get Weather</button>
        </div>
    </div>

    <script>
        const chatContainer = document.getElementById('chatContainer');
        const cityInput = document.getElementById('cityInput');
        const searchBtn = document.getElementById('searchBtn');
        
        // Store last weather data for advice requests
        let lastWeatherData = null;

        function addMessage(type, content) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            
            const label = document.createElement('div');
            label.className = 'message-label';
            label.textContent = type === 'bot' ? '🤖 Bot' : '👤 You';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            
            if (typeof content === 'string') {
                contentDiv.innerHTML = content;
            } else {
                contentDiv.appendChild(content);
            }
            
            messageDiv.appendChild(label);
            messageDiv.appendChild(contentDiv);
            chatContainer.appendChild(messageDiv);
            
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        function localTimeFromResponse(data) {
            const dtUtc = data.dt;
            const tzShift = data.timezone;
            const localTime = new Date((dtUtc + tzShift) * 1000);
            
            const year = localTime.getUTCFullYear();
            const month = String(localTime.getUTCMonth() + 1).padStart(2, '0');
            const day = String(localTime.getUTCDate()).padStart(2, '0');
            const hours = String(localTime.getUTCHours()).padStart(2, '0');
            const minutes = String(localTime.getUTCMinutes()).padStart(2, '0');
            const seconds = String(localTime.getUTCSeconds()).padStart(2, '0');
            
            return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
        }

        async function getCurrentLocation() {
            return new Promise((resolve, reject) => {
                if (!navigator.geolocation) {
                    reject(new Error('Geolocation is not supported by this browser.'));
                    return;
                }
                
                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        const lat = position.coords.latitude;
                        const lon = position.coords.longitude;
                        resolve({ lat, lon });
                    },
                    (error) => {
                        reject(error);
                    },
                    { timeout: 10000, enableHighAccuracy: true }
                );
            });
        }

        async function getWeather() {
            const city = cityInput.value.trim();
            
            if (!city) {
                alert('Please enter a city name!');
                return;
            }
            
            addMessage('user', city);
            cityInput.value = '';
            
            searchBtn.disabled = true;
            searchBtn.innerHTML = '<span class="loading"></span>';
            
            try {
                let apiUrl = `/api/weather?city=${encodeURIComponent(city)}`;
                
                // Check if user is asking for current location
                const locationKeywords = ['current location', 'my location', 'here', 'current', 'my current', 'where i am', 'my city', 'local weather', 'current weather'];
                const isLocationRequest = locationKeywords.some(keyword => city.toLowerCase().includes(keyword));
                
                // Check if user is asking for recommendations
                const recommendationKeywords = ['recommendation', 'recommendations', 'advice', 'advise', 'suggest', 'suggestion', 'what should i wear', 'what to wear', 'clothing advice', 'dress advice', 'tips', 'tip', 'help', 'guidance', 'what do you suggest', 'any advice', 'what would you recommend', 'recommend me', 'give me advice'];
                const isRecommendationRequest = recommendationKeywords.some(keyword => city.toLowerCase().includes(keyword));
                
                if (isLocationRequest) {
                    try {
                        const location = await getCurrentLocation();
                        apiUrl = `/api/weather?lat=${location.lat}&lon=${location.lon}`;
                    } catch (error) {
                        addMessage('bot', '<span class="error-message">Could not get your location. Please allow location access or try entering a city name.</span>');
                        searchBtn.disabled = false;
                        searchBtn.textContent = 'Get Weather';
                        return;
                    }
                } else if (isRecommendationRequest) {
                    // Check if it's a general advice request (no city specified)
                    const cityMatch = city.match(/(?:for|in|at)\s+([^,]+)/i);
                    if (cityMatch) {
                        // Specific city mentioned
                        const cityName = cityMatch[1].trim();
                        apiUrl = `/api/recommendations?city=${encodeURIComponent(cityName)}`;
                    } else if (lastWeatherData) {
                        // General advice request - use last weather data
                        apiUrl = `/api/advice?weather_data=${encodeURIComponent(JSON.stringify(lastWeatherData))}`;
                    } else {
                        addMessage('bot', '<span class="error-message">Please ask for weather first, then I can give you advice! Try: "Karachi" then "advice"</span>');
                        searchBtn.disabled = false;
                        searchBtn.textContent = 'Get Weather';
                        return;
                    }
                }
                
                const response = await fetch(apiUrl);
                const data = await response.json();
                
                if (data.cod !== 200) {
                    addMessage('bot', '<span class="error-message">Sorry, could not find that city. Please try again! 😔</span>');
                } else {
                    // Store weather data for future advice requests (unless it's already an advice request)
                    if (!data.is_advice_request) {
                        lastWeatherData = data;
                    }
                    
                    const localTime = localTimeFromResponse(data);
                    const cityName = `${data.name}, ${data.sys.country}`;
                    const weather = data.weather[0].description.charAt(0).toUpperCase() + data.weather[0].description.slice(1);
                    const tempKelvin = data.main.temp;
                    const tempCelsius = (tempKelvin - 273.15).toFixed(1);
                    const humidity = data.main.humidity;
                    const windSpeed = data.wind.speed;
                    
                    const weatherInfo = document.createElement('div');
                    let infoHTML = `
                        <div><strong>📍 City:</strong> ${cityName}</div>
                        <div class="weather-info">
                            <div><strong>🕐 Local Time:</strong> ${localTime}</div>
                            <div><strong>🌡️ Temperature:</strong> ${tempCelsius}°C</div>
                            <div><strong>☁️ Weather:</strong> ${weather}</div>
                            <div><strong>💧 Humidity:</strong> ${humidity}%</div>
                            <div><strong>💨 Wind Speed:</strong> ${windSpeed} m/s</div>
                        </div>
                    `;
                    
                    // Show current location indicator
                    if (data.is_current_location) {
                        infoHTML += `<div style="margin-top: 10px; padding: 8px; background: #e8f5e8; border-radius: 5px; font-size: 14px;">
                            <strong>📍 Current Location:</strong> Weather for your current location
                        </div>`;
                    }
                    
                    // Show advice request indicator
                    if (data.is_advice_request) {
                        infoHTML += `<div style="margin-top: 10px; padding: 8px; background: #fff3cd; border-radius: 5px; font-size: 14px;">
                            <strong>💡 Advice Request:</strong> Recommendations for ${cityName}
                        </div>`;
                    }
                    
                    // Show spelling correction if applicable
                    if (data.corrected_city) {
                        infoHTML += `<div style="margin-top: 10px; padding: 8px; background: #e3f2fd; border-radius: 5px; font-size: 14px;">
                            <strong>🔤 Spelling corrected:</strong> "${data.original_query}" → "${data.corrected_city}"
                        </div>`;
                    }
                    
                    // Show recommendations only when specifically requested
                    if (data.show_recommendations && data.recommendations && data.recommendations.length > 0) {
                        infoHTML += `<div style="margin-top: 15px; padding: 12px; background: #f3e5f5; border-radius: 8px; border-left: 4px solid #9c27b0;">
                            <div style="font-weight: bold; margin-bottom: 8px; color: #7b1fa2;">💡 Weather Recommendations:</div>
                            <ul style="margin: 0; padding-left: 20px;">`;
                        
                        data.recommendations.forEach(rec => {
                            infoHTML += `<li style="margin: 5px 0; font-size: 14px;">${rec}</li>`;
                        });
                        
                        infoHTML += `</ul></div>`;
                    }
                    
                    weatherInfo.innerHTML = infoHTML;
                    addMessage('bot', weatherInfo);
                }
            } catch (error) {
                addMessage('bot', `<span class="error-message">An error occurred: ${error.message}</span>`);
            } finally {
                searchBtn.disabled = false;
                searchBtn.textContent = 'Get Weather';
                cityInput.focus();
            }
        }

        searchBtn.addEventListener('click', getWeather);
        cityInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                getWeather();
            }
        });

        cityInput.focus();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/weather')
def get_weather():
    query = request.args.get('city')
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    if not query and not (lat and lon):
        return jsonify({"cod": 400, "message": "City name or coordinates are required"}), 400
    
    try:
        # Handle coordinates (current location)
        if lat and lon:
            params = {"lat": lat, "lon": lon, "appid": API_KEY}
            response = requests.get(BASE_URL, params=params)
            weather_data = response.json()
            
            # Add recommendations if weather data is successful
            if weather_data.get("cod") == 200:
                recommendations = get_weather_recommendations(weather_data)
                weather_data["recommendations"] = recommendations
                weather_data["is_current_location"] = True
            
            return jsonify(weather_data)
        
        # Handle city name queries
        # Parse the query to understand user intent
        parsed_query = parse_weather_query(query)
        
        # Handle current location requests (fallback)
        if parsed_query["type"] == "current_location":
            return jsonify({"cod": 400, "message": "Please allow location access or enter a city name"}), 400
        elif parsed_query["type"] == "recommendation":
            return jsonify({"cod": 400, "message": "Please provide a city name first, then ask for recommendations"}), 400
        else:
            # Apply spelling correction
            city = correct_spelling(parsed_query["query"])
        
        # Get weather data
        params = {"q": city, "appid": API_KEY}
        response = requests.get(BASE_URL, params=params)
        weather_data = response.json()
        
        # Only add recommendations if user specifically asks for them
        if weather_data.get("cod") == 200:
            weather_data["original_query"] = query
            weather_data["corrected_city"] = city if city != query else None
            weather_data["show_recommendations"] = False  # Default to not showing recommendations
        
        return jsonify(weather_data)
        
    except Exception as e:
        return jsonify({"cod": 500, "message": str(e)}), 500

@app.route('/api/recommendations')
def get_recommendations():
    """Get weather recommendations for a specific city"""
    city = request.args.get('city')
    if not city:
        return jsonify({"cod": 400, "message": "City name is required"}), 400
    
    try:
        # Apply spelling correction
        corrected_city = correct_spelling(city)
        
        # Get weather data first
        params = {"q": corrected_city, "appid": API_KEY}
        response = requests.get(BASE_URL, params=params)
        weather_data = response.json()
        
        if weather_data.get("cod") == 200:
            # Generate recommendations
            recommendations = get_weather_recommendations(weather_data)
            weather_data["recommendations"] = recommendations
            weather_data["show_recommendations"] = True
            weather_data["original_query"] = city
            weather_data["corrected_city"] = corrected_city if corrected_city != city else None
        
        return jsonify(weather_data)
        
    except Exception as e:
        return jsonify({"cod": 500, "message": str(e)}), 500

@app.route('/api/advice')
def get_advice():
    """Get weather advice using previous weather data"""
    weather_data_json = request.args.get('weather_data')
    if not weather_data_json:
        return jsonify({"cod": 400, "message": "No previous weather data available. Please ask for weather first."}), 400
    
    try:
        # Parse the previous weather data
        weather_data = json.loads(weather_data_json)
        
        if weather_data.get("cod") == 200:
            # Generate recommendations for the previous weather
            recommendations = get_weather_recommendations(weather_data)
            weather_data["recommendations"] = recommendations
            weather_data["show_recommendations"] = True
            weather_data["is_advice_request"] = True
        
        return jsonify(weather_data)
        
    except Exception as e:
        return jsonify({"cod": 500, "message": str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("🌤️  Weather Chatbot Server Starting...")
    print("=" * 50)
    print("\n📍 Open your browser and go to:")
    print("   http://localhost:5000")
    print("\n⚠️  Press CTRL+C to stop the server\n")
    print("=" * 50)
    app.run(debug=True, port=5000)