import pika
import json
import os
import csv
from datetime import datetime

AMQP_URL = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"

QUEUE_NAME = 'cola_registro' 
LOGS_ROOT_DIR = 'logs'        

def guardar_registro(mensaje):
    try:
        tipo = mensaje.get('tipo', 'desconocido')
        zona = mensaje.get('zona', 'desconocida')
        valor = mensaje.get('valor')
        unidad = mensaje.get('unidad')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        dir_path = os.path.join(LOGS_ROOT_DIR, tipo)
        os.makedirs(dir_path, exist_ok=True)
        
        file_path = os.path.join(dir_path, f"{zona}.csv")
        escribir_cabecera = not os.path.exists(file_path)

        with open(file_path, mode='a', newline='', encoding='utf-8') as csv_file:
            fieldnames = ['zona','timestamp', 'valor', 'unidad']
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            if escribir_cabecera:
                writer.writeheader()
            writer.writerow({'zona': zona,'timestamp': timestamp, 'valor': valor, 'unidad': unidad})
        
        print(f"  [✓] Guardado -> {tipo}/{zona}.csv: {valor}{unidad} a las {timestamp}")

    except Exception as e:
        print(f" Error al procesar o guardar el registro: {e}")

def callback(ch, method, properties, body):
    mensaje_str = body.decode('utf-8')
    print(f"\n[>] Mensaje recibido en '{method.routing_key}': {mensaje_str}")
    
    try:
        mensaje_json = json.loads(mensaje_str)
        guardar_registro(mensaje_json)
    except json.JSONDecodeError:
        print(" Error: El mensaje recibido no es un JSON válido.")
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    print("Iniciando LOGGER CONSUMER (modo seguro)...")
    
    try:
        params = pika.URLParameters(AMQP_URL)
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback, auto_ack=False)

        print(f"[*] Esperando mensajes en la cola '{QUEUE_NAME}'.")
        
        channel.start_consuming()

    except KeyboardInterrupt:
        print("\n Deteniendo el consumidor...")
    except pika.exceptions.ChannelClosedByBroker as e:
        # Este error es común si la cola no existe.
        if e.reply_code == 404:
            print(f"Error: La cola '{QUEUE_NAME}' no fue encontrada en el servidor.")
        else:
            print(f"Error inesperado del broker: {e}")
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")
    finally:
        if 'connection' in locals() and connection.is_open:
            connection.close()
            print("Conexión cerrada.")

if __name__ == '__main__':
    main()
