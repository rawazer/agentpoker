# app.py

from flask import Flask, request, jsonify
from message_parser import parse_message
from google_sheets import update_sheet

app = Flask(__name__)

@app.route("/")
def index():
    return "WhatsApp UpdateBot running!"

@app.route("/message", methods=["POST"])
def handle_message():
    data = request.json
    if not data or "content" not in data:
        return jsonify({"error": "Missing 'content'"}), 400

    message = data["content"]

    try:
        parsed = parse_message(message)
        if parsed is None:
            # Message not tagged for the bot
            return jsonify({"status": "ignored", "reason": "no tag"})

        result = update_sheet(parsed)

        if result["status"] == "missing":
            # Build a friendly message for the user
            response = "Couldn't find these names:\n"
            for name, suggestions in result["missing"].items():
                if suggestions:
                    response += f"- {name}: did you mean {', '.join(suggestions)}?\n"
                else:
                    response += f"- {name}: no close matches found.\n"
            response += "Please resend the message with corrected names."
            return jsonify({"status": "missing", "message": response})

        else:
            return jsonify({"status": "ok", "message": "✅ Table updated successfully."})

    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
