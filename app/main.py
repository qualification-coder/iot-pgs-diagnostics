from flask import Flask, jsonify, render_template
import time

app = Flask(__name__)

# --- Состояния ---
sensor_1_state = False
sensor_2_state = False
is_running = False  # Запущена ли система (нажата ли кнопка ПУСК)

# --- Таймеры ---
last_permission_time = 0
delay_seconds = 15
is_extended = False
extension_available = False

stop_initiated_time = 0
stop_delay_seconds = 10
stop_pending = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    global last_permission_time, is_extended, extension_available, is_running, stop_pending, stop_initiated_time
    
    if stop_pending:
        time_passed_stop = time.time() - stop_initiated_time
        if time_passed_stop >= stop_delay_seconds:
            is_running = False
            stop_pending = False
            print("[ЭМУЛЯЦИЯ] СИСТЕМА ОСТАНОВЛЕНА")
        else:
            return jsonify({
                "sensor_1": sensor_1_state, "sensor_2": sensor_2_state, "is_running": is_running,
                "can_start": False, "permission_relay": True, "timer_active": False, 
                "seconds_left": 0, "extension_available": False, "is_extended": False,
                "stop_pending": True, "stop_seconds_left": int(stop_delay_seconds - time_passed_stop) + 1
            })

    if not is_running:
        return jsonify({
            "sensor_1": sensor_1_state, "sensor_2": sensor_2_state, "is_running": False,
            "can_start": sensor_1_state and sensor_2_state, "permission_relay": False,
            "timer_active": False, "seconds_left": 0, "extension_available": False, "is_extended": False,
            "stop_pending": False, "stop_seconds_left": 0
        })

    both_sensors_on = sensor_1_state and sensor_2_state
    permission_relay = False
    timer_active = False
    seconds_left = 0

    if both_sensors_on:
        permission_relay = True
        last_permission_time = time.time()
        is_extended = False
        extension_available = False
    else:
        if last_permission_time > 0:
            time_passed = time.time() - last_permission_time
            if time_passed < delay_seconds:
                permission_relay = True
                timer_active = True
                seconds_left = int(delay_seconds - time_passed) + 1
                if seconds_left <= 5 and not is_extended:
                    extension_available = True
                else:
                    extension_available = False
            else:
                permission_relay = False
                is_running = False 
                last_permission_time = 0
                extension_available = False

    return jsonify({
        "sensor_1": sensor_1_state, "sensor_2": sensor_2_state, "is_running": is_running,
        "can_start": False, "permission_relay": permission_relay, "timer_active": timer_active,
        "seconds_left": seconds_left, "extension_available": extension_available, "is_extended": is_extended,
        "stop_pending": False, "stop_seconds_left": 0
    })

@app.route('/api/sensor/1/toggle')
def toggle_sensor_1():
    global sensor_1_state
    sensor_1_state = not sensor_1_state
    return jsonify({"sensor_1": sensor_1_state})

@app.route('/api/sensor/2/toggle')
def toggle_sensor_2():
    global sensor_2_state
    sensor_2_state = not sensor_2_state
    return jsonify({"sensor_2": sensor_2_state})

@app.route('/api/start')
def start_system():
    global is_running, last_permission_time, stop_pending
    stop_pending = False
    if sensor_1_state and sensor_2_state:
        is_running = True
        last_permission_time = time.time()
        print("[ЭМУЛЯЦИЯ] СИСТЕМА ЗАПУЩЕНА")
        return jsonify({"status": "started"})
    return jsonify({"status": "error"})

@app.route('/api/stop')
def stop_system():
    global stop_pending, stop_initiated_time
    if is_running:
        stop_pending = True
        stop_initiated_time = time.time()
        print("[ЭМУЛЯЦИЯ] ИНИЦИИРОВАНА ОСТАНОВКА (10 сек)")
        return jsonify({"status": "stopping"})
    return jsonify({"status": "failed"})

@app.route('/api/cancel_stop')
def cancel_stop():
    global stop_pending
    stop_pending = False
    print("[ЭМУЛЯЦИЯ] ОСТАНОВКА ОТМЕНЕНА")
    return jsonify({"status": "cancelled"})

@app.route('/api/extend')
def extend_timer():
    global last_permission_time, is_extended, extension_available
    if extension_available and not is_extended:
        last_permission_time = time.time()
        is_extended = True
        extension_available = False
        print("[ЭМУЛЯЦИЯ] Таймер ПРОДЛЕН")
        return jsonify({"status": "extended"})
    return jsonify({"status": "failed"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
