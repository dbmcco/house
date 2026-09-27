import random
import time
from datetime import datetime
from core.bus.proto_bus import bus
from energy.src.events import WeatherChangedEvent

class WeatherSimulator:
    def __init__(self, region="us-west"):
        self.region = region
        self.current_cloud_cover = 0.1
        self.current_temp = 25.0

    def run(self, iterations=10, interval=2):
        print(f"[WeatherSimulator] Starting weather simulation for {self.region}...")
        for i in range(iterations):
            # Simulate shifting weather patterns
            # Cloud cover drifts randomly
            self.current_cloud_cover = max(0.0, min(1.0, self.current_cloud_cover + random.uniform(-0.2, 0.2)))
            # Temperature drifts
            self.current_temp += random.uniform(-1.0, 1.0)

            event = WeatherChangedEvent(
                cloud_cover_percentage=self.current_cloud_cover,
                ambient_temperature_c=self.current_temp,
                timestamp=datetime.now()
            )
            bus.emit(event)
            time.sleep(interval)
        print("[WeatherSimulator] Simulation complete.")

if __name__ == "__main__":
    sim = WeatherSimulator()
    sim.run(iterations=5, interval=1)
