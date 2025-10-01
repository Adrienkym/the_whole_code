from monopoly.database import db
from datetime import datetime

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("player.id"), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey("property.id"), nullable=True)
    amount = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'rent','purchase','pass_go','tax'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "player_id": self.player_id,
            "property_id": self.property_id,
            "amount": self.amount,
            "type": self.type,
            "timestamp": self.timestamp.isoformat()
        }
