import json
from monopoly.database import db
from monopoly.models.player import Player
from monopoly.models.property import Property
from monopoly.models.game_state import GameState
from monopoly.models.transaction import Transaction

def export_game_state():
    """Return a dict representing the full game state."""
    players = [p.to_dict() for p in Player.query.order_by(Player.id).all()]
    properties = [p.to_dict() for p in Property.query.order_by(Property.id).all()]
    game_state = GameState.query.first()
    gs = game_state.to_dict() if game_state else None
    transactions = [t.to_dict() for t in Transaction.query.order_by(Transaction.timestamp).all()]
    return {
        "players": players,
        "properties": properties,
        "game_state": gs,
        "transactions": transactions
    }

def import_game_state(data):
    """Load a game state dict into the DB. This will wipe existing tables first."""
    # Very simple: drop and recreate all tables -> then add records with provided IDs.
    db.drop_all()
    db.create_all()

    # Insert players
    for p in data.get("players", []):
        player = Player(id=p.get("id"), name=p.get("name", "Player"), position=p.get("position", 0),
                        balance=p.get("balance", 1500), in_jail=p.get("in_jail", False),
                        jail_turns=p.get("jail_turns", 0))
        db.session.add(player)

    # Insert properties
    for sp in data.get("properties", []):
        prop = Property(id=sp.get("id"), name=sp.get("name", "Prop"), price=sp.get("price"),
                        rent=sp.get("rent", 0), owner_id=sp.get("owner_id"))
        db.session.add(prop)

    # Insert game state (if exists)
    gs = data.get("game_state")
    if gs:
        game_state = GameState(id=gs.get("id"), current_turn_index=gs.get("current_turn_index", 0))
        db.session.add(game_state)
    else:
        db.session.add(GameState(current_turn_index=0))

    # Transactions
    for t in data.get("transactions", []):
        tr = Transaction(id=t.get("id"), player_id=t.get("player_id"), property_id=t.get("property_id"),
                         amount=t.get("amount", 0), type=t.get("type", "unknown"))
        db.session.add(tr)

    db.session.commit()
    return True
