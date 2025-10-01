from flask import Blueprint, jsonify, request
from monopoly.models.game_state import GameState
from monopoly.database import db
from monopoly.services.dice import roll_dice
from monopoly.services.game_rules import move_player_and_handle
from monopoly.models.player import Player
from monopoly.models.property import Property
from monopoly.models.transaction import Transaction

game_bp = Blueprint("game", __name__)

@game_bp.route("/game", methods=["GET"])
def get_game_state():
    players = [p.to_dict() for p in Player.query.all()]
    properties = [p.to_dict() for p in Property.query.order_by(Property.id).all()]
    transactions = [t.to_dict() for t in Transaction.query.order_by(Transaction.timestamp.desc()).limit(50)]
    gs = GameState.query.first()
    return jsonify({
        "players": players,
        "properties": properties,
        "transactions": transactions,
        "game_state": gs.to_dict() if gs else None
    })

@game_bp.route("/game/roll_dice/<int:player_id>", methods=["POST"])
def roll_and_move(player_id):
    d1, d2 = roll_dice()
    steps = d1 + d2
    result, status = move_player_and_handle(player_id, steps)
    payload = {"dice": [d1, d2], "steps": steps}
    payload.update(result if isinstance(result, dict) else {})
    return jsonify(payload), status

@game_bp.route("/game/save", methods=["GET"])
def save_game():
    state = GameState.export_state()
    return jsonify(state), 200   # ✅ plain state dict

@game_bp.route("/game/load", methods=["POST"])
def load_game():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No state provided"}), 400

    # Clear existing DB
    Player.query.delete()
    Property.query.delete()
    Transaction.query.delete()
    db.session.commit()

    # Restore players
    for p in data.get("players", []):
        player = Player(
            id=p["id"],
            name=p["name"],
            balance=p["balance"],
            position=p["position"],
            in_jail=p["in_jail"],
            jail_turns=p["jail_turns"]
        )
        db.session.add(player)

    # Restore properties
    for prop in data.get("properties", []):
        property = Property(
            id=prop["id"],
            name=prop["name"],
            price=prop["price"],
            owner_id=prop.get("owner_id")
        )
        db.session.add(property)

    # Restore transactions
    for t in data.get("transactions", []):
        transaction = Transaction(
            id=t["id"],
            player_id=t["player_id"],
            property_id=t.get("property_id"),
            action=t["action"],
            amount=t["amount"]
        )
        db.session.add(transaction)

    db.session.commit()
    return jsonify({"message": "Game loaded"}), 200
