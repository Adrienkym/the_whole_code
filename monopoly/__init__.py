from flask import Flask
from .database import db
from flask_cors import CORS
from .routes.game import game_bp
from .routes.player import player_bp
from .routes.property import property_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object("config.Config")

    CORS(app)  # allow frontend dev to call (Vite)

    db.init_app(app)

    with app.app_context():
        db.create_all()
        # seed properties if empty
        from .board import BOARD_SPACES
        from .models.property import Property
        if Property.query.count() == 0:
            for s in BOARD_SPACES:
                p = Property(
                    id=s["id"],
                    name=s["name"],
                    price=s.get("price"),
                    rent=s.get("rent") if s.get("rent") is not None else (int((s.get("price") or 0) * 0.1) if s.get("price") else 0)
                )
                db.session.add(p)
            db.session.commit()

    # register blueprints
    app.register_blueprint(game_bp)
    app.register_blueprint(player_bp)
    app.register_blueprint(property_bp)

    return app
