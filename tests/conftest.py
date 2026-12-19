import pytest
from sqlalchemy import event
from app import create_app
from models import db

@pytest.fixture(scope='session')
def app():
    """Create a Flask application configured with an in-memory SQLite database."""
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.drop_all()

@pytest.fixture(scope='function')
def db_session(app):
    """Provide an isolated database session that rolls back all changes after each test."""
    with app.app_context():
        connection = db.engine.connect()
        transaction = connection.begin()
        db.session.bind = connection
        connection.begin_nested()

        @event.listens_for(db.session, "after_transaction_end")
        def restart_savepoint(session, trans):
            if trans.nested and not trans._parent.nested:
                session.begin_nested()

        yield db.session

        db.session.remove()
        transaction.rollback()
        connection.close()

@pytest.fixture(scope='function')
def client(app, db_session):
    """Provide a Flask test client bound to the rolled-back database session context."""
    with app.test_client() as test_client:
        yield test_client
