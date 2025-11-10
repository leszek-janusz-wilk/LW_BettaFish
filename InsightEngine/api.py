
import sys
import os
from flask import Flask, request, jsonify
import threading

# Add project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from InsightEngine.agent import DeepSearchAgent

app = Flask(__name__)

@app.route('/api/search', methods=['POST'])
def search():
    data = request.get_json()
    query = data.get('query')

    if not query:
        return jsonify({"success": False, "message": "Query is required"}), 400

    # Instantiate the agent
    agent = DeepSearchAgent()

    # Run the research in a background thread
    thread = threading.Thread(target=agent.research, args=(query,))
    thread.daemon = True
    thread.start()

    return jsonify({"success": True, "message": "Insight Engine research started."})

if __name__ == '__main__':
    # Get port from environment variable or default to 8501
    port = int(os.environ.get('PORT', 8501))
    app.run(host='0.0.0.0', port=port)
