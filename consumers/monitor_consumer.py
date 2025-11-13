# consumers/monitor_consumer.py

import pika
import json
import os
from datetime import datetime

# === Conexión al broker AMQP ===
url = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

queues = ["cola_alertas", "cola_registro", "cola_monitor"]

DATA_PATH = "logs/data.json"
MAX_ENTRIES = 1000  # para evitar que crezca infinitamente

# Asegura el archivo JSON
if not os.path.exists("logs"):
    os.makedirs("logs")
if not os.path.exists(DATA_PATH):
    with open(DATA_PATH, "w") as f:
        json.dump([], f)

def guardar_mensaje(data):
    import tempfile

    try:
        with open(DATA_PATH, "r") as f:
            mensajes = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        mensajes = []

    mensajes.append(data)
    if len(mensajes) > MAX_ENTRIES:
        mensajes = mensajes[-MAX_ENTRIES:]

    # Escritura segura con archivo temporal
    temp_fd, temp_path = tempfile.mkstemp()
    with os.fdopen(temp_fd, 'w') as tmp_file:
        json.dump(mensajes, tmp_file, indent=2)

    os.replace(temp_path, DATA_PATH)

def procesar_mensaje(ch, method, properties, body):
    try:
        mensaje = json.loads(body)
        mensaje["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        mensaje["cola"] = method.routing_key
        print(f"[📩] {mensaje}")
        guardar_mensaje(mensaje)
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"❌ Error: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag)

# Consumidores múltiples
for q in queues:
    channel.basic_consume(queue=q, on_message_callback=procesar_mensaje, auto_ack=False)

print("📡 Monitor corriendo... Ctrl+C para detener.")
try:
    channel.start_consuming()
except KeyboardInterrupt:
    connection.close()
    print("🔌 Conexión cerrada.")
