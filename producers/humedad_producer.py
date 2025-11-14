import pika
import json
import random
import time
import csv
import os
from datetime import datetime

# === Configuración del broker AMQP ===
url = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

# === Exchange de tipo topic definido en el broker ===
exchange_name = "iot_ciudad_inteligente"

# === Zonas y sus routing keys ===
zonas = {
    "centro": "humedad.centro",
    "parque": "humedad.parque",
    "zona_escolar": "humedad.zona_escolar"
}

# === Archivo CSV para registrar los envíos ===
csv_log = "logs/hum_log.csv"

# Crear archivo CSV si no existe
if not os.path.exists(csv_log):
    with open(csv_log, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "zona", "valor", "unidad", "routing_key"])

# === Función para enviar humedad ===
def enviar_humedad(zona):
    humedad = random.randint(10, 90)
    mensaje = {
        "tipo": "humedad",
        "zona": zona,
        "valor": humedad,
        "unidad": "%"
    }
    routing_key = zonas[zona]

    # Timestamp legible
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Publicar mensaje
    channel.basic_publish(
        exchange=exchange_name,
        routing_key=routing_key,
        body=json.dumps(mensaje),
        properties=pika.BasicProperties(delivery_mode=2)
    )

    # Log en consola
    print(f"[{timestamp}] [📡 Enviado] zona={zona} | valor={humedad}% | routing_key={routing_key}")

    # Registrar en CSV
    with open(csv_log, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, zona, humedad, "%", routing_key])

# === Menú de envío manual ===
def menu_manual():
    while True:
        print("\n[📝] Envío Manual:")
        print("1. Centro")
        print("2. Parque")
        print("3. Zona Escolar")
        print("4. Regresar al menú principal")
        opcion = input("Selecciona una opción: ")
        if opcion == '1':
            enviar_humedad("centro")
        elif opcion == '2':
            enviar_humedad("parque")
        elif opcion == '3':
            enviar_humedad("zona_escolar")
        elif opcion == '4':
            break
        else:
            print("❌ Opción inválida. Intenta de nuevo.")

# === Envío automatizado cada 2 segundos ===
def menu_automatizado():
    print("[🤖] Envío automático iniciado. Presiona Ctrl+C para regresar al menú...")
    try:
        while True:
            for zona in zonas:
                enviar_humedad(zona)
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n[⏹] Envío automático detenido.")

# === Menú principal ===
def menu_principal():
    while True:
        print("\n💧  HUM PRODUCER - IoT Ciudad Inteligente")
        print("1. Enviar datos manualmente")
        print("2. Envío automático (cada 2 segundos)")
        print("3. Salir")
        opcion = input("Selecciona una opción: ")
        if opcion == '1':
            menu_manual()
        elif opcion == '2':
            menu_automatizado()
        elif opcion == '3':
            print("👋 Saliendo del hum producer...")
            break
        else:
            print("❌ Opción inválida. Intenta de nuevo.")

# === Ejecutar programa ===
if __name__ == "__main__":
    menu_principal()
    connection.close()
