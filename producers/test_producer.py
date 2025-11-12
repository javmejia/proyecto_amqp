import pika
import json

# 🔗 Conexión al broker (usa tu URL)
url = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

# 📨 Definir exchange y routing key
exchange_name = "iot_ciudad_inteligente"
routing_key = "temperatura.centro"

# 📦 Crear un mensaje de prueba
mensaje = {
    "tipo": "temperatura",
    "zona": "centro",
    "valor": 27.5,
    "unidad": "°C"
}

# 📨 Publicar mensaje al exchange
channel.basic_publish(
    exchange=exchange_name,
    routing_key=routing_key,
    body=json.dumps(mensaje),
    properties=pika.BasicProperties(
        delivery_mode=2  # persistente
    )
)

print(f"[✔] Mensaje enviado → {mensaje}")
connection.close()
