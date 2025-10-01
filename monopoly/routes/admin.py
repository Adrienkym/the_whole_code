from flask import Blueprint, jsonify, request
from monopoly.services.save_load import export_game_state, import_game_state

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/game/save", methods=["GET"])
def api_save_game():
    """Return full game state JSON (client can download)."""
    data = export_game_state()
    return jsonify(data), 200

@admin_bp.route("/game/load", methods=["POST"])
def api_load_game():
    """Load game state from JSON POST body. Body must be same shape as /game/save output."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "no JSON provided"}), 400
    success = import_game_state(data)
    return jsonify({"loaded": bool(success)}), 200
