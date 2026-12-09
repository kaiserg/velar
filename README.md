# Velar

Monitoreo de bienestar para adultos mayores con celulares reciclados. 100% local, sin grabar ni transmitir video.

[English version](README.en.md)

Velar convierte celulares viejos en sensores que avisan cuando algo anda mal en casa de una persona mayor, por ejemplo una caída. El video se analiza en una computadora dentro de la misma casa y se descarta de inmediato. Hacia afuera solo sale un mensaje de texto.

## Principios

- **Nada de video sale de la casa.** Los cuadros se analizan en memoria y se descartan. No se graba ni se guarda ninguna imagen.
- **Las alertas muestran una postura, no una persona.** Lo único visual que Velar produce es una silueta de "palitos" sobre fondo negro.
- **Con conocimiento y consentimiento.** Velar es para usarse con el acuerdo de quienes viven en la casa. Tienen que saber qué hace, dónde están las cámaras y cómo apagarlas. No es una herramienta de vigilancia encubierta.
- **Zonas comunes únicamente.** Sala, cocina, pasillos y escaleras. Nunca baños ni cuartos.

## Estado del proyecto

Velar está en una etapa temprana. Hoy incluye:

- Detección de caídas por postura (persona en el suelo durante un tiempo configurable)
- Varias cámaras, cada una con su nombre de zona
- Zonas de exclusión para sofás y camas
- Alertas por Telegram con silueta opcional
- Aviso cuando una cámara deja de responder

En el plan, todavía sin construir:

- Dashboard web para nombrar dispositivos y ver el historial de eventos
- Detección de audio (golpes, pedidos de ayuda)
- Sensores Zigbee: humo, gas, botón de pánico, presencia, puertas
- Reglas que combinan señales (golpe + persona en el suelo)
- Reconocimiento de personas conocidas

## Cómo funciona

```
Celular viejo (app de cámara IP)
        │  video, solo por la WiFi de la casa
        ▼
Computadora en la casa (Velar)
  estimación de pose → reglas → alerta
        │  solo texto y silueta
        ▼
Telegram del familiar
```

## Requisitos

- Una computadora que quede encendida en la casa (una laptop vieja sirve)
- Python 3.10 o superior
- Uno o más celulares con una app de cámara IP, o una webcam para probar
- Un bot de Telegram para recibir las alertas

## Instalación

```bash
git clone https://github.com/kaiserg/velar.git
cd velar
python -m venv .venv && source .venv/bin/activate
pip install -e vision
python vision/scripts/download_model.py

cp config.example.yaml config.yaml
cp .env.example .env
```

Después:

1. Editá `config.yaml` con tus cámaras. Para probar con la webcam de la compu, usá `source: 0`.
2. Creá un bot con [@BotFather](https://t.me/BotFather) y poné el token y tu chat ID en `.env`.
3. Probá que las alertas lleguen:

```bash
velar-vision --config config.yaml --test-alert
```

4. Arrancá el servicio:

```bash
velar-vision --config config.yaml
```

Para ver la silueta en vivo mientras ajustás una cámara, instalá `opencv-python` en lugar de `opencv-python-headless` y usá `--show`.

Guía para preparar los celulares: [docs/preparar-celular.md](docs/preparar-celular.md).

## Ajustes de detección

Todos están en la sección `fall` de `config.yaml`:

| Ajuste | Qué hace |
| --- | --- |
| `horizontal_angle_deg` | Inclinación del torso a partir de la cual alguien cuenta como "en el suelo" |
| `hold_seconds` | Cuánto tiempo debe pasar en el suelo antes de alertar |
| `grace_seconds` | Huecos de detección que se toleran sin reiniciar la cuenta |
| `recover_seconds` | Tiempo sin nadie en el suelo para que la alerta se rearme |
| `ignore_zones` (por cámara) | Rectángulos donde estar acostado es normal |

## Limitaciones

- La detección depende de que la cámara vea el torso de la persona. Muebles, poca luz o ángulos muy inclinados la degradan.
- Una persona que cae fuera del campo de visión no se detecta. Por eso el plan incluye sensores y botones de pánico.
- Puede haber falsas alarmas (alguien haciendo ejercicio en el suelo) y caídas no detectadas.

## Aviso importante

Velar no es un dispositivo médico ni un sistema de emergencias. No reemplaza detectores de humo certificados, botones de asistencia profesionales ni la atención de una persona. Usalo como una capa adicional de tranquilidad, no como la única.

Los celulares viejos enchufados de forma permanente tienen riesgo de que la batería se hinche. Leé [docs/preparar-celular.md](docs/preparar-celular.md) antes de instalar uno.

## Desarrollo

```bash
pip install -e "vision[dev]"
cd vision && pytest
```

## Licencia

[MIT](LICENSE). La estimación de pose usa [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache 2.0).
