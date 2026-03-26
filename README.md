# LiDAR-Based Visual Assistance System for the Visually Impaired

A wearable assistive device prototype that uses sensor fusion and on-device AI to help visually impaired individuals navigate their environment through audio and haptic feedback.

> Built with available hardware. Because the best ideas don't wait for budget.

---

## How It Works

The system fuses data from two distance sensors, builds a real-time depth map, classifies objects using a lightweight ML model running entirely on-device, and communicates results through bone conduction audio and haptic motors — without blocking the user's natural hearing or requiring internet connectivity.

```
[LiDAR + Ultrasonic] → [Depth Map] → [MobileDepth TFLite]
        ↓                                      ↓
  [Raw Distance]                     [Enhanced Depth Map]
                                             ↓
                               [MobileNetV1 Classification]
                                             ↓
                          [Bone Conduction Audio + Haptic Motors]
```

---

## Hardware

| Component | Role |
|---|---|
| Raspberry Pi 4/5 (8GB) | Main processing unit |
| Garmin LiDAR Lite v3 | Precision distance via I2C |
| HC-SR04 Ultrasonic (×2) | Complementary distance sensors |
| DRV8833 Motor Driver | Controls haptic feedback motors |
| Vibration Motors (×2) | Directional haptic feedback |
| Bone Conduction Headset | Audio output (non-blocking hearing) |
| Pi Camera / USB Camera | Visual input for depth processing |
| 5V Li-Ion Battery Pack | Portable power |

**Why bone conduction?** The user keeps full awareness of their surrounding sounds — traffic, voices, environment — while still receiving system feedback.

**Why dual sensors?** The Garmin LiDAR provides precision at range. The HC-SR04 adds redundancy and wider angle coverage at close range. Neither alone is sufficient.

---

## Wiring

### Garmin LiDAR Lite v3 (I2C)
| LiDAR Pin | Raspberry Pi |
|---|---|
| VCC | 5V |
| GND | GND |
| SDA | GPIO 2 |
| SCL | GPIO 3 |

### HC-SR04 Ultrasonic Sensor (GPIO)
| HC-SR04 Pin | Raspberry Pi |
|---|---|
| VCC | 5V |
| GND | GND |
| TRIG | GPIO 17 |
| ECHO | GPIO 27 |

Repeat wiring pattern for additional ultrasonic sensors.

### Haptic Motors via DRV8833
| DRV8833 | Raspberry Pi |
|---|---|
| IN1 | GPIO 22 |
| IN2 | GPIO 23 |
| IN3 | GPIO 24 |
| IN4 | GPIO 25 |
| Motor 1 +/- | Vibration Motor 1 |
| Motor 2 +/- | Vibration Motor 2 |

### Audio
- Bone conduction headset → 3.5mm audio jack or USB sound card adapter

### Camera
- Pi Camera Module → CSI port
- USB Camera → any USB port

### Power
- Raspberry Pi 4/5: 5V 3A minimum (USB-C)
- LiDAR and HC-SR04 can draw from Raspberry Pi's 5V output

See the hand-drawn circuit diagram included in this repo for a full visual reference.

---

## Installation

```bash
# Enable I2C on Raspberry Pi
sudo raspi-config
# Interfacing Options → Enable I2C

sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-pip python3-smbus i2c-tools -y

pip3 install opencv-python numpy tflite-runtime open3d \
     RPi.GPIO adafruit-circuitpython-lidarlite pyttsx3
```

Download the models:

```bash
wget -O MobileDepth.tflite \
  https://storage.googleapis.com/ml-models/MobileDepth.tflite

wget -O object_classifier.tflite \
  https://storage.googleapis.com/tfhub-modules/tensorflow/lite-model/mobilenet_v1/1/default/1/mobilenet_v1_1.0_224.tflite
```

Run:

```bash
python3 vision.py
```

---

## Software Stack

- **Python 3** — main runtime
- **Open3D** — 3D point cloud reconstruction and visualization
- **TensorFlow Lite** — on-device inference (no cloud, no latency)
  - `MobileDepth.tflite` — depth map enhancement
  - `MobileNetV1` — object classification
- **OpenCV** — image processing pipeline
- **pyttsx3** — text-to-speech narration (fully offline)
- **adafruit-circuitpython-lidarlite** — LiDAR I2C driver
- **RPi.GPIO** — GPIO control for ultrasonic sensors and haptics

---

## Current Limitations

- Object classification labels are currently limited to: chair, table, wall, corridor. Expanding the label set requires retraining or a larger model.
- The depth map is generated from a single LiDAR point. A servo-mounted scanning mechanism would produce a true spatial map.
- **Next milestone:** brain-computer interface integration for direct neural feedback, bypassing audio/haptic output entirely.

---

## Project Status

**Active research prototype.** Hardware-limited but functionally complete for single-axis detection and classification.

Contributions, hardware donations, and collaboration welcome.

---

## Author

**Luis Carlos Velásquez**
End-to-End IT Engineer | 25+ years across legacy, DevOps & embedded systems

[LinkedIn](https://www.linkedin.com/in/luis-carlos-velasquez-75a11119) · [GitHub](https://github.com/vrdevelopersco)

---

## License

MIT — use it, build on it, help someone see better.
