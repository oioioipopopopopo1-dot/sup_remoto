from flask import Flask, jsonify
from flask_socketio import SocketIO
from app.routes import api  # importa o blueprint

app = Flask(__name__)
app.secret_key = 'esmagab0las'  # defina uma chave secreta para sessões
socketio = SocketIO(app)

app.register_blueprint(api)



if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)