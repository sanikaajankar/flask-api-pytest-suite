import os
import secrets
from flask import Flask, jsonify, request
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()
login_manager = LoginManager()

class User(UserMixin, db.Model):
    """Registered user model."""
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

class Task(db.Model):
    """Task CRUD model owned by a user."""
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "completed": self.completed}

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({"error": "Authentication required"}), 401

def create_app(test_config=None):
    """Application factory supporting custom test configurations."""
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') or secrets.token_hex(32)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    login_manager.init_app(app)

    @app.route('/api/register', methods=['POST'])
    def register():
        data = request.get_json() or {}
        username, password = data.get('username', '').strip(), data.get('password', '')
        if not username or len(password) < 6:
            return jsonify({"error": "Valid username and 6+ char password required"}), 400
        if User.query.filter_by(username=username).first():
            return jsonify({"error": "Username exists"}), 409
        user = User(username=username, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "Registered", "username": user.username}), 201

    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.get_json() or {}
        user = User.query.filter_by(username=data.get('username', '').strip()).first()
        if not user or not check_password_hash(user.password_hash, data.get('password', '')):
            return jsonify({"error": "Invalid credentials"}), 401
        login_user(user)
        return jsonify({"message": "Logged in"}), 200

    @app.route('/api/tasks', methods=['GET', 'POST'])
    @login_required
    def tasks():
        if request.method == 'POST':
            data = request.get_json() or {}
            title = data.get('title', '').strip()
            if not title:
                return jsonify({"error": "Title required"}), 400
            task = Task(title=title, completed=bool(data.get('completed', False)), user_id=current_user.id)
            db.session.add(task)
            db.session.commit()
            return jsonify({"task": task.to_dict()}), 201
        items = Task.query.filter_by(user_id=current_user.id).all()
        return jsonify({"tasks": [t.to_dict() for t in items]}), 200

    @app.route('/api/tasks/<int:task_id>', methods=['PUT', 'DELETE'])
    @login_required
    def task_detail(task_id):
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
        if not task:
            return jsonify({"error": "Not found"}), 404
        if request.method == 'PUT':
            data = request.get_json() or {}
            if 'title' in data and data['title'].strip():
                task.title = data['title'].strip()
            if 'completed' in data:
                task.completed = bool(data['completed'])
            db.session.commit()
            return jsonify({"task": task.to_dict()}), 200
        db.session.delete(task)
        db.session.commit()
        return jsonify({"message": "Deleted"}), 200

    with app.app_context():
        db.create_all()
    return app

if __name__ == '__main__':
    create_app().run(debug=os.getenv('FLASK_DEBUG', '0') == '1')
