# Proyecto AMQP - IoT Ciudad Inteligente - equipo37

Este proyecto contiene scripts para simular una ciudad inteligente con el uso del protocolo AMQP.

## Estructura
proyecto_amqp/
├── producers/ # Scripts que envían mensajes (p. ej. temp_producer.py)
├── consumers/ # Scripts que leen mensajes (p. ej. viewer_consumer.py)
├── logs/ # Carpeta para logs y CSV
├── .gitignore
├── requirements.txt
└── README.md

## Requisitos

- Python 3.x
- Paquete `pika`

Instalación rápida:

```bash
pip install -r requirements.txt
