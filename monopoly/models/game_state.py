from monopoly.database import db
from monopoly.models.player import Player
from monopoly.models.property import Property
from monopoly.models.transaction import Transaction

class GameState(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    current_turn_index = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            "id": self.id,
            "current_turn_index": self.current_turn_index
        }

    # -----------------------------
    # EXPORT DB STATE (for save)
    # -----------------------------
    @staticmethod
    def export_state():
        players = [p.to_dict() for p in Player.query.all()]
        properties = [p.to_dict() for p in Property.query.all()]
        transactions = [t.to_dict() for t in Transaction.query.all()]
        gs = GameState.query.first()
        return {
            "players": players,
            "properties": properties,
            "transactions": transactions,
            "game_state": gs.to_dict() if gs else None
        }

    # -----------------------------
    # IMPORT DB STATE (for load)
    # -----------------------------
    @staticmethod
    def import_state():
        # For now, just re-export what’s in DB.
        # Later, we could actually restore from a JSON snapshot.
        return GameState.export_state()
