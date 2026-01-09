from flask import Flask, request, jsonify, render_template_string
import requests
import os
from datetime import datetime

from dotenv import load_dotenv

# Load .env variables (local dev only)
load_dotenv()

app = Flask(__name__)

# Configuration
API_KEY = os.getenv('WEATHER_API_KEY', 'demo_key')
BASE_URL = 'http://api.weatherapi.com/v1/current.json'

# Simple HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Weather Check App</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
        .container { background: #f4f4f4; padding: 30px; border-radius: 10px; }
        input { width: 70%; padding: 10px; margin: 10px 0; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
        button:hover { background: #0056b3; }
        .result { margin-top: 20px; padding: 15px; background: white; border-radius: 5px; }
        .error { color: red; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🌤️ Weather Check App</h1>
        <p>DevOps Portfolio Project - CI/CD Pipeline Demo</p>
        <input type="text" id="city" placeholder="Enter city name (e.g., London)">
        <button onclick="getWeather()">Get Weather</button>
        <div id="result" class="result" style="display:none;"></div>
    </div>
    <script>
        async function getWeather() {
            const city = document.getElementById('city').value;
            const resultDiv = document.getElementById('result');
            
            if (!city) {
                resultDiv.innerHTML = '<p class="error">Please enter a city name</p>';
                resultDiv.style.display = 'block';
                return;
            }
            
            try {
                const response = await fetch(`/api/weather?city=${city}`);
                const data = await response.json();
                
                if (data.error) {
                    resultDiv.innerHTML = `<p class="error">${data.error}</p>`;
                } else {
                    resultDiv.innerHTML = `
                        <h2>${data.city}, ${data.country}</h2>
                        <p><strong>Temperature:</strong> ${data.temperature}°C</p>
                        <p><strong>Feels Like:</strong> ${data.feels_like}°C</p>
                        <p><strong>Conditions:</strong> ${data.description}</p>
                        <p><strong>Humidity:</strong> ${data.humidity}%</p>
                        <p><strong>Wind Speed:</strong> ${data.wind_speed} m/s</p>
                        <p><em>Updated: ${data.timestamp}</em></p>
                    `;
                }
                resultDiv.style.display = 'block';
            } catch (error) {
                resultDiv.innerHTML = '<p class="error">Failed to fetch weather data</p>';
                resultDiv.style.display = 'block';
            }
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/health')
def health():
    """Health check endpoint for container orchestration"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    }), 200

@app.route('/api/weather')
def get_weather():
    """API endpoint to fetch weather data from WeatherAPI.com"""
    city = request.args.get('city', '').strip()
    
    if not city:
        return jsonify({'error': 'City parameter is required'}), 400
    
    try:
        params = {
            'key': API_KEY,   # WeatherAPI.com uses "key" instead of "appid"
            'q': city,
            'aqi': 'no'       # optional: disables air quality info
        }
        
        response = requests.get(BASE_URL, params=params, timeout=10)
        data = response.json()
        
        if 'error' in data:
            return jsonify({'error': data['error'].get('message', 'Unknown API error')}), 400
        
        weather_data = {
            'city': data['location']['name'],
            'country': data['location']['country'],
            'temperature': data['current']['temp_c'],
            'feels_like': data['current'].get('feelslike_c', data['current']['temp_c']),
            'description': data['current']['condition']['text'],
            'humidity': data['current']['humidity'],
            'wind_speed': round(data['current']['wind_kph'] / 3.6, 1),  # kph → m/s
            'timestamp': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
        }
        
        return jsonify(weather_data), 200
        
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timed out'}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Failed to fetch weather data: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=False)
