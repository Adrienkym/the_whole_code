from flask import Blueprint, request, jsonify
from monopoly.services.game_rules import buy_property, pay_rent
from monopoly.models.property import Property

property_bp = Blueprint("property", __name__)

@property_bp.route("/property/", methods=["GET"])
def list_properties():
    props = Property.query.order_by(Property.id).all()
    return jsonify([p.to_dict() for p in props])

@property_bp.route("/property/buy", methods=["POST"])
def buy():
    data = request.get_json()
    player_id = data.get("player_id")
    property_id = data.get("property_id")
    result, status = buy_property(player_id, property_id)
    return jsonify(result), status

@property_bp.route("/property/rent", methods=["POST"])
def rent():
    data = request.get_json()
    player_id = data.get("player_id")
    property_id = data.get("property_id")
    result, status = pay_rent(player_id, property_id)
    return jsonify(result), status
