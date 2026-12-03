from flask import Flask, jsonify

app = Flask(__name__)

# Имитация состояния "железа" (эмуляция)
relay_state = False
sensor_value = 42

@app.route('/')
def index():
    return "API сервер работает. Используйте /api/status, /api/relay/on, /api/relay/off"

@app.route('/api/status')
def get_status():
    return jsonify({
        "sensor_value": sensor_value,
        "relay_state": relay_state,
        "status": "OK"
    })

@app.route('/api/relay/on')
def relay_on():
    global relay_state
    relay_state = True
    print("[ЭМУЛЯЦИЯ] Реле ВКЛЮЧЕНО")
    return jsonify({"message": "Relay is ON", "relay_state": relay_state})

@app.route('/api/relay/off')
def relay_off():
    global relay_state
    relay_state = False
    print("[ЭМУЛЯЦИЯ] Реле ВЫКЛЮЧЕНО")
    return jsonify({"message": "Relay is OFF", "relay_state": relay_state})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
