import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

store = {}

FORWARDING_ADDRESS = os.getenv("FORWARDING_ADDRESS")

def forward_request(method, key, data=None):
    """Forward request to main instance if this is a forwarding instance."""
    url = f"http://{FORWARDING_ADDRESS}/kvs/{key}"
    try:
        response = requests.request(method, url, json=data)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException:
        return jsonify({"error": "Cannot forward request"}), 503

@app.route('/kvs/<key>', methods=['PUT'])
def put_value(key):
    if FORWARDING_ADDRESS:
        return forward_request('PUT', key, request.get_json())
    
    data = request.get_json()

    if not data or 'value' not in data:
        return jsonify({"error": "PUT request does not specify a value"}), 400

    val = data['value']

    if len(key) > 50:
        return jsonify({"error": "Key is too long"}), 400

    if key in store:
        store[key] = val
        return jsonify({"result": "replaced"}), 200
    else:
        store[key] = val
        return jsonify({"result": "created"}), 201

@app.route('/kvs/<key>', methods=['GET'])
def get_value(key):
    if FORWARDING_ADDRESS:
        return forward_request('GET', key)
    
    if key in store:
        return jsonify({"result": "found", "value": store[key]}), 200
    else:
        return jsonify({"error": "Key does not exist"}), 404

@app.route('/kvs/<key>', methods=['DELETE'])
def delete_value(key):
    if FORWARDING_ADDRESS:
        return forward_request('DELETE', key)
    
    if key in store:
        del store[key]
        return jsonify({"result": "deleted"}), 200
    else:
        return jsonify({"error": "Key does not exist"}), 404

@app.route('/kvs', defaults={'key': ''}, methods=['GET', 'PUT', 'DELETE'])
def empty_key_error(key):
    return jsonify({"error": "Key cannot be empty"}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8090)