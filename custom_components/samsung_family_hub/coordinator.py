from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import SmartThingsApi, SmartThingsApiError
from .const import DOMAIN, UPDATE_INTERVAL_SECONDS


class SamsungFamilyHubCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(
        self,
        hass: HomeAssistant,
        api: SmartThingsApi,
        device_id: str,
    ) -> None:
        super().__init__(
            hass,
            logger=__import__("logging").getLogger(__name__),
            name=DOMAIN,
            update_interval=timedelta(seconds=UPDATE_INTERVAL_SECONDS),
        )
        self.api = api
        self.device_id = device_id

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.api.get_status(self.device_id)
        except SmartThingsApiError as err:
            raise UpdateFailed(str(err)) from err

    async def async_command(
        self,
        component: str,
        capability: str,
        command: str,
        arguments: list[Any] | None = None,
    ) -> None:
        await self.api.command(
            self.device_id,
            component,
            capability,
            command,
            arguments,
        )
        await self.async_request_refresh()


def attr_value(
    data: dict[str, Any],
    component: str,
    capability: str,
    attribute: str,
    default: Any = None,
) -> Any:
    return (
        data.get("components", {})
        .get(component, {})
        .get(capability, {})
        .get(attribute, {})
        .get("value", default)
    )
