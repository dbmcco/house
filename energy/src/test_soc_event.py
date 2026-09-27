from datetime import datetime
from core.bus.proto_bus import bus
from energy.src.events import EnergyBatterySoCChangedEvent

def on_soc_changed(event: EnergyBatterySoCChangedEvent):
    print(f"[Listener] Received SoC update for {event.battery_id}: {event.soc_percentage}% at {event.timestamp}")

def main():
    # 1. Setup subscription
    bus.subscribe(EnergyBatterySoCChangedEvent, on_soc_changed)
    print("[Producer] Subscribed to EnergyBatterySoCChangedEvent")

    # 2. Simulate an event emission
    print("[Producer] Emitting a new SoC event...")
    event = EnergyBatterySoCChangedEvent(
        battery_id="enphase-alpha",
        soc_percentage=85.5,
        timestamp=datetime.now()
    )
    bus.emit(event)

if __name__ == "__main__":
    main()
