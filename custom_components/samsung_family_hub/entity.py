from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SamsungFamilyHubCoordinator


class SamsungFamilyHubEntity(CoordinatorEntity[SamsungFamilyHubCoordinator]):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SamsungFamilyHubCoordinator,
        device_name: str,
        unique_suffix: str,
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_{unique_suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name=device_name,
            manufacturer="Samsung Electronics",
            model="Family Hub refrigerator",
        )
