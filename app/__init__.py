from flask import Flask
from flask_socketio import SocketIO
from .models import db

app = Flask(__name__)
socketio = SocketIO(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydb.sqlite3'
app.config['SECRET_KEY'] = 'adminlol'  # Troque por uma chave forte e secreta!
db.init_app(app)

with app.app_context():
    from .routes import api
    app.register_blueprint(api)
    from .main import camera_bp
    app.register_blueprint(camera_bp)
    from . import models

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)