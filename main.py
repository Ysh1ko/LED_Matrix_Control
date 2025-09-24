from flask import Flask, request, render_template
import serial
import serial.tools.list_ports
import time

app = Flask(__name__)

def find_arduino_port():
    """Find the Arduino port automatically"""
    ports = serial.tools.list_ports.comports()
    arduino_port = None

    print("Available COM ports:")
    for port in ports:
        print(f"  {port.device}: {port.description}")
        if 'Arduino' in port.description or 'CH340' in port.description or 'USB Serial' in port.description:
            arduino_port = port.device
            break

    return arduino_port

def connect_arduino(port=None):
    """Try to connect to Arduino with error handling"""
    if port is None:
        port = find_arduino_port()

    if port is None:
        print("No Arduino found automatically. Please check your connection.")
        return None

    try:
        arduino = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)
        print(f"Arduino connected successfully on {port}!")
        return arduino
    except serial.SerialException as e:
        print(f"Failed to connect to {port}: {e}")
        if "PermissionError" in str(e) or "Access is denied" in str(e):
            print("SOLUTION: Close Arduino IDE Serial Monitor and restart this program!")
        return None
    except Exception as e:
        print(f"Unexpected error connecting to {port}: {e}")
        return None

arduino = connect_arduino()

if arduino is None:
    print("\nTrying manual ports...")
    manual_ports = ['COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8']
    for port in manual_ports:
        print(f"Trying {port}...")
        arduino = connect_arduino(port)
        if arduino is not None:
            break

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/set')
def set_led():
    global arduino
    try:
        x = int(request.args.get('x'))
        y = int(request.args.get('y'))
        r = int(request.args.get('r'))
        g = int(request.args.get('g'))
        b = int(request.args.get('b'))

        # Bounds checking
        if not (0 <= x < 16 and 0 <= y < 16):
            return "Error: x or y out of range (0–15)", 400
        if not all(0 <= val <= 255 for val in (r, g, b)):
            return "Error: RGB values must be 0–255", 400

        if arduino is None:
            print("Attempting to reconnect to Arduino...")
            arduino = connect_arduino()
            if arduino is None:
                return 'Error: Arduino not connected', 500

        # Send command
        command = bytes([x, y, r, g, b])
        arduino.write(command)
        arduino.flush()

        print(f"Sent: x={x}, y={y}, r={r}, g={g}, b={b}")
        return 'OK'

    except serial.SerialException as e:
        print(f"Serial error: {e}")
        arduino = None
        return f'Serial Error: {str(e)}', 500
    except Exception as e:
        print(f"General error: {e}")
        return f'Error: {str(e)}', 500

    
if __name__ == '__main__':
    if arduino is None:
        print("\nWARNING: Arduino not connected")
    else:
        print(f"\nArduino ready on {arduino.port}")

    app.run(host='localhost', port=5000, debug=False, use_reloader=False)