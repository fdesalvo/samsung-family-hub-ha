from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy, UnitOfPower, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_DEVICE_NAME, DOMAIN
from .coordinator import SamsungFamilyHubCoordinator, attr_value
from .entity import SamsungFamilyHubEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: SamsungFamilyHubCoordinator = hass.data[DOMAIN][entry.entry_id]
    name = entry.data[CONF_DEVICE_NAME]
    entities: list[SensorEntity] = []

    for component, label in (
        ("cooler", "Temperatura frigorifero"),
        ("freezer", "Temperatura freezer"),
    ):
        if component in coordinator.data.get("components", {}):
            entities.append(
                SamsungTemperatureSensor(
                    coordinator,
                    name,
                    component,
                    label,
                )
            )

    main = coordinator.data.get("components", {}).get("main", {})
    if "samsungce.energyManagement" in main:
        entities.append(SamsungMonthlyEnergySensor(coordinator, name))
    if "powerConsumptionReport" in main:
        entities.append(SamsungPowerSensor(coordinator, name))
    if "custom.waterFilter" in main:
        entities.append(SamsungWaterFilterSensor(coordinator, name))

    async_add_entities(entities)


class SamsungTemperatureSensor(SamsungFamilyHubEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: SamsungFamilyHubCoordinator,
        device_name: str,
        component: str,
        label: str,
    ) -> None:
        super().__init__(coordinator, device_name, f"{component}_temperature")
        self._component = component
        self._attr_name = label

    @property
    def native_value(self):
        return attr_value(
            self.coordinator.data,
            self._component,
            "temperatureMeasurement",
            "temperature",
        )


class SamsungMonthlyEnergySensor(SamsungFamilyHubEntity, SensorEntity):
    _attr_name = "Energia mese corrente"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(self, coordinator, device_name):
        super().__init__(coordinator, device_name, "monthly_energy")

    @property
    def native_value(self):
        value = attr_value(
            self.coordinator.data,
            "main",
            "samsungce.energyManagement",
            "thisMonthEnergyConsumption",
        )
        return None if value is None else round(float(value) / 1000, 3)


class SamsungPowerSensor(SamsungFamilyHubEntity, SensorEntity):
    _attr_name = "Potenza istantanea"
    _attr_device_class = SensorDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, device_name):
        super().__init__(coordinator, device_name, "instantaneous_power")

    @property
    def native_value(self):
        report = attr_value(
            self.coordinator.data,
            "main",
            "powerConsumptionReport",
            "powerConsumption",
            {},
        ) or {}
        return report.get("power")


class SamsungWaterFilterSensor(SamsungFamilyHubEntity, SensorEntity):
    _attr_name = "Stato filtro acqua"
    _attr_icon = "mdi:water"

    def __init__(self, coordinator, device_name):
        super().__init__(coordinator, device_name, "water_filter_status")

    @property
    def native_value(self):
        return attr_value(
            self.coordinator.data,
            "main",
            "custom.waterFilter",
            "waterFilterStatus",
        )

    @property
    def extra_state_attributes(self):
        return {
            "utilizzo": attr_value(
                self.coordinator.data,
                "main",
                "custom.waterFilter",
                "waterFilterUsage",
            ),
            "tipo_reset": attr_value(
                self.coordinator.data,
                "main",
                "custom.waterFilter",
                "waterFilterResetType",
            ),
        }
