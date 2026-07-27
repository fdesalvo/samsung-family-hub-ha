from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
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

    for component, label in (
        ("cooler", "Porta frigorifero"),
        ("freezer", "Porta freezer"),
    ):
        if component in coordinator.data.get("components", {}):
            entities.append(
                SamsungDoorSensor(coordinator, name, component, label)
            )

    async_add_entities(entities)


class SamsungDoorSensor(SamsungFamilyHubEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.DOOR

    def __init__(
        self,
        coordinator: SamsungFamilyHubCoordinator,
        device_name: str,
        component: str,
        label: str,
    ) -> None:
        super().__init__(coordinator, device_name, f"{component}_door")
        self._component = component
        self._attr_name = label

    @property
    def is_on(self) -> bool | None:
        state = attr_value(
            self.coordinator.data,
            self._component,
            "contactSensor",
            "contact",
        )
        if state is None:
            return None
        return str(state).lower() == "open"
