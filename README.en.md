# Velar

Wellbeing monitoring for older adults using recycled phones. 100% local, with no video recorded or transmitted.

[Versión en español](README.md)

*Velar* is Spanish for watching over someone with care. It turns old phones into sensors that alert a family member when something goes wrong at home, such as a fall. Video is analyzed on a computer inside the same house and discarded immediately. Only a text message leaves the home.

## Principles

- **No video leaves the house.** Frames are analyzed in memory and discarded. Nothing is recorded or saved.
- **Alerts show a posture, not a person.** The only image Velar produces is a stick figure on a black background.
- **Knowledge and consent.** Velar is meant to be used with the agreement of the people living in the home. It is not a covert surveillance tool.
- **Common areas only.** Never bathrooms or bedrooms.

## Status

Early stage. Today it includes posture-based fall detection, multiple cameras with zone names, ignore zones for sofas and beds, Telegram alerts with an optional stick-figure image, and a notice when a camera goes offline.

Planned and not built yet: web dashboard, audio detection, Zigbee sensors (smoke, gas, panic button, presence, doors), rules that combine signals, and recognition of known people.

## Quick start

```bash
git clone https://github.com/kaiserg/velar.git
cd velar
python -m venv .venv && source .venv/bin/activate
pip install -e vision
python vision/scripts/download_model.py
cp config.example.yaml config.yaml
cp .env.example .env
velar-vision --config config.yaml --test-alert
velar-vision --config config.yaml
```

Set `source: 0` in `config.yaml` to try it with your laptop webcam. The full documentation is in Spanish for now.

## Important

Velar is not a medical device or an emergency system. It does not replace certified smoke detectors, professional assistance buttons or human care. Old phones left plugged in permanently carry a risk of battery swelling, so read the phone setup guide before installing one.

## License

[MIT](LICENSE). Pose estimation uses [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache 2.0).
