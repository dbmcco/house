from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class EnergyBatterySoCChangedEvent:
    battery_id: str
    soc_percentage: float
    timestamp: datetime

@dataclass
class EnergySolarProductionChangedEvent:
    array_id: str
    power_watts: float
    timestamp: datetime

@dataclass
class EnergyGridPriceChangedEvent:
    region: str
    price_per_kwh: float
    timestamp: datetime

@dataclass
class WeatherChangedEvent:
    cloud_cover_percentage: float  # 0.0 to 1.0
    ambient_temperature_c: float
    timestamp: datetime
