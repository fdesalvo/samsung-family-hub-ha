from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_DEVICE_NAME, DOMAIN
from .coordinator import SamsungFamilyHubCoordinator, attr_value
from .entity import SamsungFamilyHubEntity


@dataclass(frozen=True)
class SwitchDescription:
    key: str
    name: str
    component: str
    capability: str
    attribute: str
    on_command: str
    off_command: str
    on_arguments: list[Any] | None = None
    off_arguments: list[Any] | None = None


DESCRIPTIONS = (
    SwitchDescription(
        "power_cool",
        "Power Cool",
        "main",
        "samsungce.powerCool",
        "activated",
        "activate",
        "deactivate",
    ),
    SwitchDescription(
        "power_freeze",
        "Power Freeze",
        "main",
        "samsungce.powerFreeze",
        "activated",
        "activate",
        "deactivate",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: SamsungFamilyHubCoordinator = hass.data[DOMAIN][entry.entry_id]
    name = entry.data[CONF_DEVICE_NAME]
    components = coordinator.data.get("components", {})
    entities: list[SwitchEntity] = []

    for description in DESCRIPTIONS:
        if description.capability in components.get(description.component, {}):
            entities.append(
                SamsungCapabilitySwitch(
                    coordinator,
                    name,
                    description,
                )
            )

    for component, label in (
        ("icemaker", "Macchina del ghiaccio"),
        ("icemaker-02", "Macchina del ghiaccio 2"),
        ("icemaker-03", "Macchina del ghiaccio 3"),
    ):
        if "switch" in components.get(component, {}):
            entities.append(
                SamsungIcemakerSwitch(
                    coordinator,
                    name,
                    component,
                    label,
                )
            )

    async_add_entities(entities)


class SamsungCapabilitySwitch(SamsungFamilyHubEntity, SwitchEntity):
    def __init__(
        self,
        coordinator: SamsungFamilyHubCoordinator,
        device_name: str,
        description: SwitchDescription,
    ) -> None:
        super().__init__(coordinator, device_name, description.key)
        self._description = description
        self._attr_name = description.name

    @property
    def is_on(self) -> bool | None:
        value = attr_value(
            self.coordinator.data,
            self._description.component,
            self._description.capability,
            self._description.attribute,
        )
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_command(
            self._description.component,
            self._description.capability,
            self._description.on_command,
            self._description.on_arguments,
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_command(
            self._description.component,
            self._description.capability,
            self._description.off_command,
            self._description.off_arguments,
        )


class SamsungIcemakerSwitch(SamsungFamilyHubEntity, SwitchEntity):
    def __init__(
        self,
        coordinator: SamsungFamilyHubCoordinator,
        device_name: str,
        component: str,
        label: str,
    ) -> None:
        super().__init__(coordinator, device_name, f"{component}_switch")
        self._component = component
        self._attr_name = label

    @property
    def is_on(self) -> bool | None:
        value = attr_value(
            self.coordinator.data,
            self._component,
            "switch",
            "switch",
        )
        if value is None:
            return None
        return str(value).lower() == "on"

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_command(
            self._component,
            "switch",
            "on",
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_command(
            self._component,
            "switch",
            "off",
        )
