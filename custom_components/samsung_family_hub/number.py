from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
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
    entities = []

    for component, label, fallback_min, fallback_max in (
        ("cooler", "Temperatura impostata frigorifero", 1, 7),
        ("freezer", "Temperatura impostata freezer", -23, -15),
    ):
        if component in coordinator.data.get("components", {}):
            entities.append(
                SamsungTemperatureSetpoint(
                    coordinator,
                    name,
                    component,
                    label,
                    fallback_min,
                    fallback_max,
                )
            )

    async_add_entities(entities)


class SamsungTemperatureSetpoint(SamsungFamilyHubEntity, NumberEntity):
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.BOX

    def __init__(
        self,
        coordinator: SamsungFamilyHubCoordinator,
        device_name: str,
        component: str,
        label: str,
        fallback_min: float,
        fallback_max: float,
    ) -> None:
        super().__init__(
            coordinator,
            device_name,
            f"{component}_cooling_setpoint",
        )
        self._component = component
        self._attr_name = label

        range_value = attr_value(
            coordinator.data,
            component,
            "thermostatCoolingSetpoint",
            "coolingSetpointRange",
            {},
        ) or {}
        self._attr_native_min_value = range_value.get("minimum", fallback_min)
        self._attr_native_max_value = range_value.get("maximum", fallback_max)
        self._attr_native_step = range_value.get("step", 1)

    @property
    def native_value(self) -> float | None:
        return attr_value(
            self.coordinator.data,
            self._component,
            "thermostatCoolingSetpoint",
            "coolingSetpoint",
        )

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_command(
            self._component,
            "thermostatCoolingSetpoint",
            "setCoolingSetpoint",
            [value],
        )
