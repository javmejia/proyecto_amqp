# Proyecto AMQP - IoT Ciudad Inteligente - equipo37

Este proyecto implementa un sistema de simulación de ciudad inteligente utilizando el protocolo **AMQP** (Advanced Message Queuing Protocol) para el intercambio de mensajes en tiempo real entre productores y consumidores. Incluye productores de datos de temperatura, múltiples consumidores especializados y un dashboard web para visualización.

## 📁 Estructura del proyecto

```
proyecto_amqp/
├── producers/              # Scripts productores de datos
│   ├── temp_producer.py    # Productor de datos de temperatura por zonas
│   └── test_producer.py    # Script de prueba para el productor
├── consumers/              # Scripts consumidores de mensajes
│   ├── viewer_consumer.py  # Consumidor para visualizar mensajes en tiempo real
│   ├── monitor_consumer.py # Consumidor para monitoreo y alertas
│   └── test_consumer.py    # Script de prueba para consumidores
├── dashboard/              # Aplicación web Flask
│   ├── app.py              # Servidor Flask principal
│   ├── static/             # Archivos CSS, JS
│   │   └── main.js
│   └── templates/          # Plantillas HTML
│       └── index.html
├── logs/                   # Registros y datos persistentes
│   ├── data.json           # Datos JSON procesados
│   └── temp_log.csv        # Log de temperaturas en CSV
├── requirements.txt        # Dependencias del proyecto
└── README.md              # Este archivo
```

## 🧰 Requisitos

- **Python 3.x**
- **Paquetes Python:**
  - [`pika`](https://pypi.org/project/pika/) - Cliente AMQP para Python
  - [`flask`](https://flask.palletsprojects.com/) - Framework web para el dashboard
- **Servidor AMQP:** CloudAMQP (configurado en la nube)

## 📦 Instalación

1. **Clona o descarga este repositorio:**
   ```bash
   cd proyecto_amqp
   ```

2. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Uso

### Productor de Temperatura
Simula lecturas de temperatura en diferentes zonas de la ciudad:
```bash
python producers/temp_producer.py
```
- **Zonas:** centro, parque, zona_escolar
- **Routing keys:** temperatura.centro, temperatura.parque, temperatura.zona_escolar
- **Registro:** Las temperaturas se guardan en `logs/temp_log.csv`

### Consumidor Visor
Visualiza mensajes en tiempo real desde las colas:
```bash
python consumers/viewer_consumer.py
```
- Muestra eventos de las colas: `cola_alertas`, `cola_registro`, `cola_monitor`
- Útil para debugging y monitoreo en consola

### Consumidor Monitor
Monitorea datos y genera alertas:
```bash
python consumers/monitor_consumer.py
```
- Procesa mensajes de temperatura
- Genera alertas cuando se superan umbrales

### Dashboard Web
Visualiza datos en una interfaz web interactiva:
```bash
python dashboard/app.py
```
- Abre tu navegador en: `http://localhost:5000`
- Muestra datos desde `logs/data.json`
- Interfaz con gráficos y información en tiempo real

## 🔗 Configuración AMQP

El proyecto está configurado para conectarse a un broker AMQP en la nube (CloudAMQP). Los parámetros de conexión están incluidos en los scripts de productores y consumidores.

- **Exchange:** `iot_ciudad_inteligente` (tipo topic)
- **Colas:** cola_alertas, cola_registro, cola_monitor

## � Flujo de Datos

1. **Productor** → Genera datos de temperatura y los publica en el exchange
2. **Exchange** → Distribuye mensajes a las colas según routing keys
3. **Consumidores** → Procesan mensajes desde sus respectivas colas
4. **Dashboard** → Lee datos procesados desde `logs/data.json` y los visualiza

## 🧪 Testing

Scripts de prueba disponibles:
- `producers/test_producer.py` - Prueba el envío de mensajes
- `consumers/test_consumer.py` - Prueba la recepción de mensajes

## 📝 Logs

- **CSV:** `logs/temp_log.csv` - Registro histórico de temperaturas
- **JSON:** `logs/data.json` - Datos procesados para el dashboard

## ⚙️ Requisitos Adicionales

Para un funcionamiento completo:
- Acceso a internet (para conectar con CloudAMQP)
- Puerto 5000 disponible (para el dashboard Flask)
- Navegador web moderno (para visualizar el dashboard)

## 📄 Licencia

Este proyecto es parte de la práctica de IoT - equipo37

---