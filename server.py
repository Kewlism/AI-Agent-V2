from flask import Flask, request, jsonify
from flask_cors import CORS
import backend

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/api/plan_trip', methods=['POST'])
def plan_trip():
    data = request.json
    # Extract new inputs (with defaults if missing)
    dest = data.get('destination', 'Paris')
    dur = data.get('duration', '3')
    trav = data.get('travelers', '2 Adults')
    exp = data.get('experience', 'Premium')
    
    print(f"⚡ API REQUEST: {dest} | {dur} Days | {trav} | {exp}")
    
    try:
        # Pass all inputs to the Agent
        trip_data = backend.generate_trip_plan(dest, dur, trav, exp)
        return jsonify(trip_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 SERVER STARTED: http://localhost:5000")
    print("📡 Server is accessible at http://127.0.0.1:5000")
    # Explicitly bind to 127.0.0.1 (localhost) to ensure proper connection
    app.run(host='127.0.0.1', port=5000, debug=True)