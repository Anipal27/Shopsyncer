from flask import Flask, render_template, jsonify
from api_client import fetch_shopify_products, update_inventory
from datetime import datetime
from config import BIGCOMMERCE_URL, BIGCOMMERCE_ACCESS_TOKEN
import json

app = Flask(__name__)
logs = []  # In-memory log storage

def save_logs_to_file(logs):
    try:
        with open('logs.json', 'w') as f:  # Overwrite instead of append
            json.dump(logs, f, indent=2)
    except Exception as e:
        print(f"Failed to save logs to file: {str(e)}")

@app.route('/', methods=['GET'])
def dashboard():
    return render_template('index.html', logs=logs)

@app.route('/sync', methods=['GET', 'POST'])
def trigger_sync():
    global logs
    try:
        items = fetch_shopify_products()
        logs = []  # Clear previous logs
        new_logs = []

        for item in items:
            result = update_inventory(
                BIGCOMMERCE_URL,
                BIGCOMMERCE_ACCESS_TOKEN,
                item
            )

            log_entry = {
                "id": item.get('id'),
                "product": item.get('product'),
                "inventory": item.get('inventory'),
                "sku": item.get('sku'),
                "status": result.get("status"),
                "error": result.get("error", ""),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            new_logs.append(log_entry)

        logs = new_logs  # Update in-memory logs
        save_logs_to_file(new_logs)  # Overwrite logs.json
        return jsonify({"logs": new_logs, "status": "success"}), 200

    except Exception as e:
        return jsonify({"status": "error", "error": f"Sync failed: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)