#!/usr/bin/env python3
"""
Serial magnetic data plotter: reads from serial and plots 3D magnetic field in real-time.
Usage: python3 serial_plotter_magnetic.py [duration]
"""

import sys
import serial
import serial.tools.list_ports
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
import json
import time


def find_serial_port():
    """Find the first available ACM/USB serial port."""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "Pico" in port.description:
            print(f"[+] Found serial port: {port.device}")
            return port.device
    print("[-] No ACM/USB serial ports found.")
    return None


def plot_magnetic_data(duration=None):
    """Read serial data and plot 3D magnetic field."""
    port = find_serial_port()
    if not port:
        return

    port = serial.Serial(port, 112500)

    data = {"x": [], "y": [], "z": []}
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")
    ax.set_title("Magnetic Field (uT)")
    ax.set_xlabel("X (uT)")
    ax.set_ylabel("Y (uT)")
    ax.set_zlabel("Z (uT)")
    ax.set_xlim([-2, 2])
    ax.set_ylim([-2, 2])
    ax.set_zlim([-2, 2])

    # (line,) = ax.plot([], [], [], lw=2)
    quiver = ax.quiver([], [], [], [], [], [])
    ax.view_init(elev=20, azim=-60)

    start_time = time.time()
    update_needed = False

    def update(frame):
        global update_needed
        quiver = []
        elapsed = time.time() - start_time
        if duration is not None and elapsed >= duration:
            print(f"[+] Duration ({duration}s) reached.")
            plt.close(fig)
            return []

        if port.in_waiting > 0:
            data_bytes = port.read(port.in_waiting)
            for serial_line in data_bytes.decode("utf-8").splitlines():
                serial_line = serial_line.strip()
                if not serial_line:
                    continue
                # Convert single quotes to double quotes
                serial_line = serial_line.replace("'", '"')
                try:
                    obj = json.loads(serial_line)
                    if "mag" in obj and len(obj["mag"]) == 3:
                        mag = obj["mag"]

                        ax.clear()
                        ax.set_title("Magnetic Field (uT)")
                        ax.set_xlabel("X (uT)")
                        ax.set_ylabel("Y (uT)")
                        ax.set_zlabel("Z (uT)")
                        ax.set_xlim([-2, 2])
                        ax.set_ylim([-2, 2])
                        ax.set_zlim([-2, 2])

                        return ax.quiver([0], [0], [0], [mag[0]], [mag[1]], [mag[2]])
                        # quiver.set(0, 0, 0, mag[0], mag[1], mag[2])
                except json.JSONDecodeError:
                    pass
        else:
            time.sleep(0.005)

        # time.sleep(0.2)
        return []

    ani = FuncAnimation(fig, update, interval=20, frames=10)
    ani.save("ani.mp4", writer="ffmpeg", fps=30)
    plt.show()


if __name__ == "__main__":
    duration = int(sys.argv[1]) if len(sys.argv) > 1 else None
    plot_magnetic_data(duration)
