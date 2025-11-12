import pika
import json
from datetime import datetime

# 🔗 Conexión al broker AMQP
url = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

# 📋 Colas a inspeccionar
queues = ["cola_alertas", "cola_registro", "cola_monitor"]

print("\n🧼 Limpiando colas: leyendo y confirmando mensajes...\n")

for q in queues:
    print(f"=== Cola: {q} ===")
    message_count = 0

    while True:
        method_frame, header_frame, body = channel.basic_get(queue=q, auto_ack=False)

        if method_frame is None:
            break  # Cola vacía

        try:
            message = json.loads(body)
        except Exception:
            message = body.decode("utf-8")

        timestamp = (
            datetime.fromtimestamp(header_frame.timestamp).isoformat()
            if header_frame and header_frame.timestamp
            else "N/A"
        )

        print(f"[🕓 {timestamp}] → {message}")
        channel.basic_ack(delivery_tag=method_frame.delivery_tag)
        message_count += 1

    print(f"[✔] {message_count} mensajes confirmados y eliminados.\n" + "-" * 40)

connection.close()