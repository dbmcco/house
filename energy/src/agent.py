from core.bus.proto_bus import bus
from energy.src.events import (
    EnergyBatterySoCChangedEvent,
    EnergySolarProductionChangedEvent,
    EnergyGridPriceChangedEvent
)

class EnergyController:
    def __init__(self):
        # Registering listeners
        bus.subscribe(EnergyBatterySoCChangedEvent, self._on_soc_changed)
        bus.subscribe(EnergySolarProductionChangedEvent, self._on_solar_changed)
        bus.subscribe(EnergyGridPriceChangedEvent, self._on_price_changed)

    def _on_soc_changed(self, event: EnergyBatterySoCChangedEvent):
        status = "OK"
        if event.soc_percentage < 30.0:
            status = "LOW BATTERY ALERT!"
        print(f"[Agent: EnergyController] SoC Update -> {event.battery_id}: {event.soc_percentage:.1f}% ({status})")

    def _on_solar_changed(self, event: EnergySolarProductionChangedEvent):
        print(f"[Agent: EnergyController] Solar Update -> {event.array_id}: {event.power_watts:.1f}W")

    def _on_price_changed(self, event: EnergyGridPriceChangedEvent):
        status = "NORMAL"
        if event.price_per_kwh > 0.35:
            status = "HIGH PRICE ALERT!"
        print(f"[Agent: EnergyController] Price Update -> {event.region}: ${event.price_per_kwh:.2f}/kWh ({status})")

    def run(self):
        print("[Agent: EnergyController] Controller active and listening...")

if __name__ == "__main__":
    # This is just for testing the agent in isolation
    from energy.src.simulator import EnergySimulator
    controller = EnergyController()
    sim = EnergySimulator()
    sim.run(iterations=5, interval=0.5)
