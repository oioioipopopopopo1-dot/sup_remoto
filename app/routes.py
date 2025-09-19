import mysql.connector
from flask import Blueprint, jsonify, request, render_template, session, redirect, url_for, Response
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import time
from app import socketio 
import threading

api = Blueprint('api', __name__)

@api.route('/')
def index():
    if not session.get('usuario_id'):
        return redirect(url_for('api.login'))
    rows = []
    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT id, cod_loja, cod_pos, nome_operador, data_hora, status, ramal FROM queue WHERE status IN (0, 1)')
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        rows = [{'cod_loja': "Nenhum", 'cod_pos': "Nenhum", 'nome_operador': "Nenhum"}]
    return render_template('index.html', rows=rows)

@api.route('/api/hello', methods=['GET'])
def hello():
    return jsonify(message="Hello, World!")

@api.route('/api/data', methods=['POST'])
def data():
    json_data = request.get_json()
    return jsonify(received=json_data), 201

@api.route('/api/data/<int:data_id>', methods=['GET'])
def get_data(data_id):
    # Placeholder for data retrieval logic
    return jsonify(data_id=data_id, message="Data retrieved successfully")

@api.route('/atualizar_status', methods=['POST'])
def atualizar_status():
    data = request.json
    id = data.get('id')
    status = data.get('status')
    cod_loja = data.get('cod_loja')
    cod_pos = data.get('cod_pos')
    nome_operador = data.get('nome_operador')
    operacao = data.get('operacao')
    descricao = data.get('descricao')

    operacao_map = {
        "cancelar-cupom": 1,
        "cancelar-item": 2,
        "pesquisa-produto": 3,
        "digitar-codigo": 4,
        "desconto-item": 5
    }
    cod_operacao = operacao_map.get(operacao, None)

    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor(dictionary=True)
        if status is not None:
            if int(status) == 1:
                agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                cursor.execute(
                    "UPDATE queue SET status = %s, data_hora_atendido = %s WHERE id = %s",
                    (status, agora, id)
                )
            elif int(status) == 2:
                agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                cursor.execute(
                    """
                    UPDATE queue
                    SET
                        cod_loja = %s,
                        cod_pos = %s,
                        nome_operador = %s,
                        cod_operacao = %s,
                        descricao = %s,
                        status = 2,
                        data_hora_finalizado = %s
                    WHERE id = %s
                    """,
                    (cod_loja, cod_pos, nome_operador, cod_operacao, descricao, agora, id)
                )
            else:
                cursor.execute(
                    "UPDATE queue SET status = %s WHERE id = %s",
                    (status, id)
                )
            conn.commit()
            cursor.close()
            conn.close()
            return jsonify(success=True)
        
        # Busca os valores atuais
        cursor.execute("SELECT cod_loja, cod_pos, nome_operador FROM queue WHERE id = %s", (id,))
        row = cursor.fetchone()
        if not row:
            return jsonify(success=False, error="Linha não encontrada"), 404

        # Se algum campo do input estiver vazio, mantém o valor antigo
        cod_loja = int(cod_loja) if cod_loja else row['cod_loja']
        cod_pos = int(cod_pos) if cod_pos else row['cod_pos']
        nome_operador = nome_operador if nome_operador else row['nome_operador']

        if str(status) == "2":
            agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute(
                """
                UPDATE queue
                SET
                    cod_loja = %s,
                    cod_pos = %s,
                    nome_operador = %s,
                    cod_operacao = %s,
                    descricao = %s,
                    status = 2,
                    data_hora_finalizado = %s
                WHERE id = %s
                """,
                (cod_loja, cod_pos, nome_operador, cod_operacao, descricao, agora, id)
            )
        else:
            cursor.execute(
                """
                UPDATE queue
                SET
                    cod_loja = %s,
                    cod_pos = %s,
                    nome_operador = %s,
                    cod_operacao = %s,
                    descricao = %s,
                    status = %s
                WHERE id = %s
                """,
                (cod_loja, cod_pos, nome_operador, cod_operacao, descricao, status, id)
            )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify(success=True)
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500
    
@api.route('/get_camera_url', methods=['POST'])
def get_camera_url():
    data = request.json
    cod_loja = data.get('cod_loja')
    cod_pos = data.get('cod_pos')
    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT ip, usuario, senha, url FROM cameras WHERE cod_loja = %s AND cod_pdv = %s",
            (cod_loja, cod_pos)
        )
        camera = cursor.fetchone()
        cursor.close()
        conn.close()
        if not camera:
            return jsonify(success=False, error="Câmera não encontrada"), 404
        # Monta a URL RTSP
        rtsp_url = f"rtsp://{camera['usuario']}:{camera['senha']}@{camera['ip']}:554{camera['url']}"
        return jsonify(success=True, rtsp_url=rtsp_url)
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500

@api.route('/registro')
def registro():
    return render_template('registro.html')

@api.route('/registrar_usuario', methods=['POST'])
def registrar_usuario():
    data = request.get_json()
    usuario = data.get('usuario')
    senha = data.get('senha')

    if not usuario or not senha:
        return jsonify(success=False, error="Usuário e senha são obrigatórios.")

    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor(dictionary=True)
        # Verifica se já existe usuário
        cursor.execute("SELECT id FROM usuarios WHERE usuario = %s", (usuario,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify(success=False, error="Usuário já existe.")

        senha_hash = generate_password_hash(senha, method='pbkdf2:sha256')
        cursor.execute(
            "INSERT INTO usuarios (usuario, senha, tipo) VALUES (%s, %s, 1)",
            (usuario, senha_hash)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify(success=True)
    except Exception as e:
        return jsonify(success=False, error=str(e))

@api.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    data = request.get_json()
    usuario = data.get('usuario')
    senha = data.get('senha')
    if not usuario or not senha:
        return jsonify(success=False, error="Usuário e senha são obrigatórios.")
    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, senha FROM usuarios WHERE usuario = %s", (usuario,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if user and check_password_hash(user['senha'], senha):
            session['usuario_id'] = user['id']
            return jsonify(success=True)
        else:
            return jsonify(success=False, error="Usuário ou senha inválidos.")
    except Exception as e:
        print("Erro no login:", e)  # Mostra o erro real no terminal
        return jsonify(success=False, error="Erro ao conectar ao banco.")


@api.route('/registro_maquina', methods=['POST'])
def registro_maquina():
    data = request.get_json()
    nome_maquina = data.get('nome_maquina')
    codigo_maquina = data.get('codigo_maquina')
    codigo_loja = data.get('codigo_loja')
    codigo_acesso_remoto = data.get('codigo_acesso_remoto')

    if not all([nome_maquina, codigo_maquina, codigo_loja, codigo_acesso_remoto]):
        return jsonify(success=False, error="Todos os campos são obrigatórios.")

    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pdv (nome_pdv, cod, cod_loja, cod_acesso_remoto) VALUES (%s, %s, %s, %s)",
            (nome_maquina, codigo_maquina, codigo_loja, codigo_acesso_remoto)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify(success=True)
    except Exception as e:
        return jsonify(success=False, error=str(e))

@api.route('/registro_maquina', methods=['GET'])
def registro_maquina_form():
    return render_template('registro_maquina.html')

@api.before_request
def require_login():
    # Permite acesso à rota de login e arquivos estáticos
    allowed_routes = ['api.login']
    if request.endpoint in allowed_routes or request.endpoint == 'static':
        return
    if not session.get('usuario_id'):
        return redirect(url_for('api.login'))

@api.route('/get_ramal', methods=['POST'])
def get_ramal():
    data = request.json
    cod_loja = data.get('cod_loja')
    cod_pos = data.get('cod_pos')
    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT ramal FROM ramais WHERE cod_loja = %s AND cod_pos = %s",
            (cod_loja, cod_pos)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            return jsonify({'success': True, 'ramal': row['ramal']})
        else:
            return jsonify({'success': False, 'error': 'Ramal não encontrado'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@api.route('/get_chamadas')
def get_chamadas():
    conn = mysql.connector.connect(
        host='192.168.99.99',
        user='desenv',
        password='tr4n21t',
        database='sup_remoto'
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, cod_loja, cod_pos, nome_operador, data_hora, status, ramal FROM queue WHERE status IN (0, 1) ORDER BY id DESC')
    chamadas = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({'success': True, 'chamadas': chamadas})

@api.route('/chamadas_tbody')
def chamadas_tbody():
    conn = mysql.connector.connect(
        host='192.168.99.99',
        user='desenv',
        password='tr4n21t',
        database='sup_remoto'
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, cod_loja, cod_pos, nome_operador, data_hora, status, ramal FROM queue ORDER BY id DESC LIMIT 50')
    chamadas = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('partials/chamadas_tbody.html', chamadas=chamadas)

@api.route('/queue_events')
def queue_events():
    def event_stream():
        last_id = None
        while True:
            conn = mysql.connector.connect(
                host='192.168.99.99',
                user='desenv',
                password='tr4n21t',
                database='sup_remoto'
            )
            cursor = conn.cursor()
            cursor.execute('SELECT MAX(id) FROM queue')
            row = cursor.fetchone()
            conn.close()
            if row and row[0] != last_id:
                last_id = row[0]
                yield f"data: {last_id}\n\n"
            time.sleep(2)  # Ajuste o tempo conforme necessário
    return Response(event_stream(), mimetype="text/event-stream")

def start_monitor(socketio):
    def monitor_queue():
        last_id = None
        while True:
            try:
                conn = mysql.connector.connect(
                    host='192.168.99.99',
                    user='desenv',
                    password='tr4n21t',
                    database='sup_remoto'
                )
                cursor = conn.cursor(dictionary=True)
                cursor.execute('SELECT id, ramal FROM queue ORDER BY id DESC LIMIT 1')
                row = cursor.fetchone()
                conn.close()
                if row and row['id'] != last_id:
                    last_id = row['id']
                    ramal = row['ramal']
                    print(f"Novo id detectado: {last_id}, ramal: {ramal}")
                    socketio.emit('nova_chamada', {'id': last_id, 'ramal': ramal})
                time.sleep(2)
            except Exception as e:
                print("Erro no monitor_queue:", e)
                time.sleep(5)
    threading.Thread(target=monitor_queue, args=(), daemon=True).start()

start_monitor(socketio)
try:
    from app import socketio
    start_monitor(socketio)
except ImportError:
    pass

@api.route('/registro_ramal', methods=['GET'])
def registro_ramal_form():
    return render_template('registro_ramal.html')

@api.route('/registrar_ramal', methods=['POST'])
def registrar_ramal():
    data = request.get_json()
    ramal = data.get('ramal')
    cod_loja = data.get('cod_loja')
    cod_pos = data.get('cod_pos')

    if not all([ramal, cod_loja, cod_pos]):
        return jsonify(success=False, error="Todos os campos são obrigatórios.")

    try:
        conn = mysql.connector.connect(
            host='192.168.99.99',
            user='desenv',
            password='tr4n21t',
            database='sup_remoto'
        )
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO ramais (ramal, cod_loja, cod_pos) VALUES (%s, %s, %s)",
            (ramal, cod_loja, cod_pos)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify(success=True)
    except Exception as e:
        return jsonify(success=False, error=str(e))

