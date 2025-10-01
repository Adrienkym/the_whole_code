from flask import Blueprint, request, jsonify
from monopoly.database import db
from monopoly.models.player import Player
from monopoly.services.game_rules import attempt_get_out

player_bp = Blueprint("player", __name__)

@player_bp.route("/player/", methods=["POST"])
def add_player():
    data = request.get_json()
    name = data.get("name") or data.get("username") or "Player"
    player = Player(name=name)
    db.session.add(player)
    db.session.commit()
    return jsonify(player.to_dict())

@player_bp.route("/player/", methods=["GET"])
def list_players():
    players = Player.query.all()
    return jsonify([p.to_dict() for p in players])

@player_bp.route("/player/<int:player_id>/attempt_get_out", methods=["POST"])
def post_attempt_get_out(player_id):
    data = request.get_json() or {}
    pay = data.get("pay", False)
    res, status = attempt_get_out(player_id, pay)
    return jsonify(res), status
