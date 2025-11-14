import pika
import json
import random
import time
import csv
import os
from datetime import datetime

AMQP_URL = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(AMQP_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()

EXCHANGE_NAME = "iot_ciudad_inteligente"

ZONAS = {
    "centro": "aire.centro",
    "parque": "aire.parque",
    "zona_escolar": "aire.zona_escolar"
}

CSV_LOG_DIR = "logs"
CSV_LOG_FILE = os.path.join(CSV_LOG_DIR, "air_log.csv")

os.makedirs(CSV_LOG_DIR, exist_ok=True)


if not os.path.exists(CSV_LOG_FILE):
    with open(CSV_LOG_FILE, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "zona", "valor", "unidad", "routing_key"])

# enviar datos de calidad del aire (CO₂)
def enviar_dato_aire(zona):
    """
    Genera un dato de CO₂, lo envía al exchange y lo registra localmente.
    """
    valor_co2 = random.randint(350, 750) if random.random() < 0.9 else random.randint(801, 1200)
    
    mensaje = {
        "tipo": "aire",
        "zona": zona,
        "valor": valor_co2,
        "unidad": "ppm"
    }

    routing_key = ZONAS[zona]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    channel.basic_publish(
        exchange=EXCHANGE_NAME,
        routing_key=routing_key,
        body=json.dumps(mensaje),
        properties=pika.BasicProperties(delivery_mode=2)
    )

    print(f"[{timestamp}] [Enviado] zona={zona} | valor={valor_co2} ppm | routing_key={routing_key}")

    with open(CSV_LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, zona, valor_co2, "ppm", routing_key])

def menu_manual():
    while True:
        print("\n[MANUAL] Envío de datos de Calidad del Aire (CO₂):")
        print("1. Centro")
        print("2. Parque")
        print("3. Zona Escolar")
        print("4. Regresar al menú principal")
        opcion = input("Selecciona una opción: ")

        if opcion == '1':
            enviar_dato_aire("centro")
        elif opcion == '2':
            enviar_dato_aire("parque")
        elif opcion == '3':
            enviar_dato_aire("zona_escolar")
        elif opcion == '4':
            break
        else:
            print("Opción inválida. Intenta de nuevo.")

def menu_automatizado():
    print("\n[AUTO] Envío automático iniciado.")
    try:
        while True:
            zona_aleatoria = random.choice(list(ZONAS.keys()))
            enviar_dato_aire(zona_aleatoria)
            time.sleep(5)
    except KeyboardInterrupt:
        print("\n[AUTO] Envío automático detenido.")

def menu_principal():
    while True:
        print("\n" + "="*40)
        print("  PRODUCER DE CALIDAD DEL AIRE (CO₂)  ")
        print("      IoT Ciudad Inteligente")
        print("="*40)
        print("1. Enviar datos manualmente")
        print("2. Iniciar envío automático (cada 5 segundos)")
        print("3. Salir")
        opcion = input("Selecciona una opción: ")

        if opcion == '1':
            menu_manual()
        elif opcion == '2':
            menu_automatizado()
        elif opcion == '3':
            print("\n Saliendo del productor de aire.")
            break
        else:
            print("Opción inválida. Intenta de nuevo.")

if __name__ == "__main__":
    menu_principal()
    connection.close()
