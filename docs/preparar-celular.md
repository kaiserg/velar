# Preparar un celular viejo como cámara

## Primero, la batería

Un celular enchufado las 24 horas con una batería degradada puede hincharse, y una batería hinchada es un riesgo de incendio.

- **No usés un celular con la batería hinchada.** Si la tapa trasera está levantada o abombada, o la pantalla se despega, ese teléfono no sirve para esto.
- **Evitá que pase al 100% todo el día.** Lo ideal es mantenerlo entre 40% y 60% con un enchufe inteligente que corte y reanude la corriente, o con el límite de carga del sistema si tu teléfono lo ofrece.
- **Ubicalo en un lugar ventilado.** Lejos del sol directo, de cortinas y de espacios cerrados.
- **Revisalo cada cierto tiempo.** Si se calienta mucho o cambia de forma, desconectalo.

## Configurar el teléfono

1. Restaurá el celular de fábrica y no le pongás cuentas personales.
2. Conectalo a la WiFi de la casa. Si el router lo permite, usá una red separada o de invitados, porque un teléfono sin actualizaciones de seguridad no debería tener acceso a los demás dispositivos.
3. Instalá una app de cámara IP que transmita por la red local.
4. En la app, poné usuario y contraseña, bajá la resolución a 640x480 y desactivá cualquier función de nube o grabación.
5. Desactivá la optimización de batería para esa app, para que Android no la cierre.
6. Asignale una IP fija al teléfono desde el router.
7. Anotá la dirección del video y agregala en `config.yaml`.

## Dónde ponerlo

- A la altura del pecho o más arriba, con vista amplia del piso de la habitación.
- Lo más nivelado posible. La detección mide la inclinación del torso respecto a la imagen, así que una cámara torcida da falsas alarmas.
- Evitá apuntar hacia ventanas, porque el contraluz dificulta la detección.
- Solo en zonas comunes. Nunca en baños ni cuartos.

## Sofás y camas

Si la cámara ve un sofá donde alguien se acuesta, marcá esa zona en `ignore_zones` para que no genere alertas. Usá `--show` para ver la silueta en vivo y calcular las proporciones del rectángulo.

## Hablarlo con quienes viven en la casa

Antes de instalar nada, mostrales la vista de silueta para que vean qué es lo único que el sistema percibe. Acordá con ellos dónde van las cámaras y explicales que pueden taparlas o desconectarlas cuando quieran.
