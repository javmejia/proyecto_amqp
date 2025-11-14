import pika
import json

# 🧭 Menú de selección de tipo de sensor
print("Selecciona el tipo de sensor a monitorear:")
print("  1. Humedad")
print("  2. Temperatura")
print("  3. Aire (CO₂)")
print("  4. Todos")
print("  0. Volver al menú")

opcion = None
while opcion not in ("0", "1", "2", "3", "4"):
    opcion = input("Opción: ").strip()

# Si selecciona 0, salir de la función
if opcion == "0":
    print("Volviendo al menú...")
    exit()

if opcion == "1":
    SENSOR_FILTER = {"humedad"}
    print("Monitoreando solo HUMEDAD")
elif opcion == "2":
    SENSOR_FILTER = {"temperatura"}
    print("Monitoreando solo TEMPERATURA")
elif opcion == "3":
    SENSOR_FILTER = {"aire"}
    print("Monitoreando solo AIRE (CO₂)")
else:
    SENSOR_FILTER = {"humedad", "temperatura", "aire"}
    print("Monitoreando TODOS los tipos de sensor")

# === Conexión al broker ===
url = "amqps://feljnlok:MWHsTa2a9Swd35um5qCKSg_p4Ja2CwzW@duck.lmq.cloudamqp.com/feljnlok"
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

queue_name = "cola_alertas"

# === Colores consola ===
RESET = "\033[0m"
RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BLUE = "\033[94m"

# === Umbrales por tipo de sensor ===
THRESHOLDS = {
    "temperatura": {"min": 18.0, "max": 30.0},   # °C
    "humedad": {"min": 30.0, "max": 70.0},       # %
    "aire": {"min": 0.0, "max": 800.0},          # ppm (CO₂ aceptable)
}

def detectar_tipo_sensor(mensaje):
    """
    Determina el tipo de sensor:
    1) usando campo 'tipo'
    2) usando la unidad
    """
    tipo = mensaje.get("tipo")

    if tipo:
        return tipo.lower()

    # fallback por unidad
    unidad = mensaje.get("unidad", "").lower()

    if "°c" in unidad:
        return "temperatura"
    if "%" in unidad:
        return "humedad"
    
    # por defecto: aire/co2
    return "aire"

def clasificar_alerta(tipo, valor):
    """
    Clasifica el nivel según umbrales.
    Retorna: (nivel, texto, color, icono)
    """
    umbrales = THRESHOLDS.get(tipo)
    minimo = umbrales["min"]
    maximo = umbrales["max"]

    # — BAJO —
    if valor < minimo:
        if tipo == "temperatura": icono = "❄️"
        elif tipo == "humedad": icono = "🌵"
        else: icono = "💨"
        return "BAJO", "por debajo del umbral", BLUE, icono

    # — ALTO —
    if valor > maximo:
        if tipo == "temperatura": icono = "🔥"
        elif tipo == "humedad": icono = "🌊"
        else: icono = "😷"
        return "ALTO", "por encima del umbral", RED, icono

    # — OK —
    if tipo == "temperatura": icono = "🌡️"
    elif tipo == "humedad": icono = "💧"
    else: icono = "🟢"

    return "OK", "Dentro de rango", GREEN, icono

def callback(ch, method, properties, body):
    try:
        mensaje = json.loads(body)
    except Exception:
        return  # mensaje mal formado

    tipo = detectar_tipo_sensor(mensaje)

    # Filtrado según menú
    if tipo not in SENSOR_FILTER:
        return

    zona = mensaje.get("zona", "desconocida")
    valor = mensaje.get("valor")
    unidad = mensaje.get("unidad", "")

    if valor is None:
        return

    nivel, texto_alerta, color, icono = clasificar_alerta(tipo, valor)

    # Mostrar alerta
    if nivel == "OK":
        print(
            f"{color}{icono} [{tipo.upper()}] Zona: {zona} → {valor}{unidad} | {texto_alerta}{RESET}"
        )
    else:
        print(
            f"{color}⚠️ [{tipo.upper()}] Zona: {zona} → {valor}{unidad} | {icono} Nivel {texto_alerta}{RESET}"
        )

# === Consumidor ===
try:
    channel.basic_consume(
        queue=queue_name,
        on_message_callback=callback,
        auto_ack=True
    )

    print(f"\nEsperando mensajes en '{queue_name}'...")
    print("Presiona Ctrl+C para volver al menú\n")
    channel.start_consuming()

except KeyboardInterrupt:
    print("\n\nCerrando conexión...")
    channel.stop_consuming()
    connection.close()
    print("✅ Desconectado correctamente. Volviendo al menú...")

