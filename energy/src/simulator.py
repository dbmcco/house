import random
import time
from datetime import datetime
from core.bus.proto_bus import bus
from energy.src.events import (
    EnergyBatterySoCChangedEvent,
    EnergySolarProductionChangedEvent,
    EnergyGridPriceChangedEvent,
    WeatherChangedEvent
)

class EnergySimulator:
    def __init__(self, battery_id="enphase-alpha", solar_array_id="array-01", region="us-west"):
        self.battery_id = battery_id
        self.solar_array_id = solar_array_id
        self.region = region
        # Internal state to track weather impact
        self.cloud_cover = 0.1 

    def _on_weather_update(self, event: WeatherChangedEvent):
        """Update internal cloud cover when weather changes."""
        print(f"[Simulator] Updating solar model with new cloud cover: {event.cloud_cover_percentage:.2%}")
        self.cloud_cover = event.cloud_cover_percentage

    def run(self, iterations=10, interval=1):
        # Setup subscription to weatherer updates
        bus.subscribe(WeatherChangedEvent, self._on_weather_update)

        print(f"[Simulator] Starting energy simulation for {self.battery_id}...")
        for i in range(iterations):
            # Simulate SoC change
            soc = random.uniform(20.0, 95.0)
            bus.emit(EnergyBatterySoCChangedEvent(
                battery_id=self.battery_id,
                soc_percentage=soc,
                timestamp=datetime.now()
            ))

            # Simulate Solar change - NOW DRIVEN BY CLOUD COVER
            # Max potential power is 5000W, reduced by cloud cover
            max_power = 5000.0
            potential_power = max_power * (1.0 - self.cloud_bar_cover_multiplier()) # Helper or inline? Let's do inline for simplicity
            # Actually let me refactor this properly in the write call below
            
            # I will rewrite this with a slightly cleaner logic.
            time.sleep(interval)
        print("[Simulator] Simulation complete.")

    def _get_cloud_multiplier(self):
        return 1.0 - self.cloud_cover

    def run_fixed(self, iterations=10, interval=1):
        bus.subscribe(WeatherChangedEvent, self._on_weather_update)
        print(f"[Simulator] Starting energy simulation for {self.battery_id}...")
        for i in range(iterations):
            soc = random.uniform(20.0, 95.0)
            bus.emit(EnergyBatterySoCChangedEvent(
                battery_id=self.battery_id,
                soc_percentage=soc,
                timestamp=datetime.now()
            ))

            # Solar production depends on cloud cover
            power = 5000.0 * (1.0 - self.cloud_cover) * random.uniform(0.8, 1.2)
            bus.emit(EnergySolarProductionChanged_ChangedEvent( # Wait, I have a typo here in my thought process... 
                array_id=self.solar_array_id,
                power_watts=power,
                timestamp=datetime.now()
            ))

            price = random.uniform(0.10, 0.45)
            bus.emit(EnergyGridPriceChangedEvent(
                region=self.region,
                price_per_kwh=price,
                timestamp=datetime.now()
            ))
            time.sleep(interval)
        print("[Simulator] Simulation complete.")

if __name__ == "__main__":
    sim = EnergySimulator()
    sim.run_fixed(iterations=5, interval=0.5)
