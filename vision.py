import time
import cv2
import numpy as np
import board
import busio
import adafruit_lidarlite
import RPi.GPIO as GPIO
import open3d as o3d  # For Point Cloud Visualization
import tflite_runtime.interpreter as tflite  # ML Integration
import pyttsx3  # Text-to-Speech for Narration

# Load Pre-trained Models
DEPTH_MODEL_PATH = "MobileDepth.tflite"  # Pre-trained model for depth enhancement
CLASSIFICATION_MODEL_PATH = "object_classifier.tflite"  # Pre-trained model for object classification

depth_interpreter = tflite.Interpreter(model_path=DEPTH_MODEL_PATH)
depth_interpreter.allocate_tensors()
depth_input_details = depth_interpreter.get_input_details()
depth_output_details = depth_interpreter.get_output_details()

class_interpreter = tflite.Interpreter(model_path=CLASSIFICATION_MODEL_PATH)
class_interpreter.allocate_tensors()
class_input_details = class_interpreter.get_input_details()
class_output_details = class_interpreter.get_output_details()

# Configure Text-to-Speech (TTS)
engine = pyttsx3.init()

def narrate(message):
    engine.say(message)
    engine.runAndWait()

# Setup GPIO for HC-SR04
HC_SR04_TRIGGER = 17
HC_SR04_ECHO = 27
GPIO.setmode(GPIO.BCM)
GPIO.setup(HC_SR04_TRIGGER, GPIO.OUT)
GPIO.setup(HC_SR04_ECHO, GPIO.IN)

# Setup I2C for Garmin LiDAR Lite v3
i2c = busio.I2C(board.SCL, board.SDA)
lidar = adafruit_lidarlite.LIDARLite(i2c)

# Function to get distance from HC-SR04
def get_ultrasonic_distance():
    GPIO.output(HC_SR04_TRIGGER, True)
    time.sleep(0.00001)
    GPIO.output(HC_SR04_TRIGGER, False)
    
    start_time = time.time()
    stop_time = time.time()
    
    while GPIO.input(HC_SR04_ECHO) == 0:
        start_time = time.time()
    while GPIO.input(HC_SR04_ECHO) == 1:
        stop_time = time.time()
    
    elapsed_time = stop_time - start_time
    distance = (elapsed_time * 34300) / 2  # Convert to cm
    return round(distance, 2)

# Function to get distance from Garmin LiDAR Lite v3
def get_lidar_distance():
    try:
        return lidar.distance
    except RuntimeError:
        return None

# Function to enhance depth map using MobileDepth
def enhance_depth_map(depth_map):
    input_shape = depth_input_details[0]['shape'][1:3]
    resized = cv2.resize(depth_map, input_shape)
    resized = np.expand_dims(resized, axis=0).astype(np.float32) / 255.0

    depth_interpreter.set_tensor(depth_input_details[0]['index'], resized)
    depth_interpreter.invoke()

    enhanced_output = depth_interpreter.get_tensor(depth_output_details[0]['index'])
    enhanced_depth = (enhanced_output[0] * 255).astype(np.uint8)
    return cv2.resize(enhanced_depth, (400, 400))

# Function to classify objects using a TFLite model
def classify_objects(depth_map):
    input_shape = class_input_details[0]['shape'][1:3]
    resized = cv2.resize(depth_map, input_shape)
    resized = np.expand_dims(resized, axis=0).astype(np.float32) / 255.0

    class_interpreter.set_tensor(class_input_details[0]['index'], resized)
    class_interpreter.invoke()

    output_data = class_interpreter.get_tensor(class_output_details[0]['index'])
    predicted_class = np.argmax(output_data)
    confidence = np.max(output_data)

    return predicted_class, confidence

# Labels for object classification model
labels = {0: "silla", 1: "mesa", 2: "pared", 3: "pasillo"}

# Function to process depth map, classify objects, and narrate results
def process_and_narrate(depth_map):
    enhanced_depth = enhance_depth_map(depth_map)
    predicted_class, confidence = classify_objects(enhanced_depth)

    if confidence > 0.6:  # Confidence threshold
        label = labels.get(predicted_class, "objeto desconocido")
        message = f"Detectado: {label} con confianza del {confidence * 100:.1f} por ciento."
        print(message)
        narrate(message)

# Generate depth map from LiDAR distance
def generate_depth_map(lidar_distance, max_distance=4000):
    depth_map = np.zeros((400, 400), dtype=np.uint8)
    depth_gradient = int((lidar_distance / max_distance) * 255)
    depth_map[:, :] = depth_gradient
    return depth_map

try:
    while True:
        lidar_distance = get_lidar_distance()
        ultrasonic_distance = get_ultrasonic_distance()

        if lidar_distance:
            depth_map = generate_depth_map(lidar_distance)  # Generate depth map
            process_and_narrate(depth_map)  # Analyze and narrate

        print(f"LiDAR Distance: {lidar_distance} cm | Ultrasonic Distance: {ultrasonic_distance} cm")
        time.sleep(0.5)

except KeyboardInterrupt:
    print("Exiting...")
    GPIO.cleanup()
