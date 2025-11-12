import pika
import json

url = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

queue_name = "cola_monitor"  # puedes probar también cola_alertas o cola_registro

def callback(ch, method, properties, body):
    mensaje = json.loads(body)
    print(f"[📩] Mensaje recibido en {queue_name}: {mensaje}")

channel.basic_consume(
    queue=queue_name,
    on_message_callback=callback,
    auto_ack=True
)

print(f"[🔗] Esperando mensajes en {queue_name}... (Ctrl+C para salir)")
channel.start_consuming()
