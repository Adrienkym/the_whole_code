import pytest
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app import app as flask_app

from monopoly.database import db

@pytest.fixture
def app():
    # Use the real create_app app but configure for testing
    flask_app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
