from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SmartThingsApi, SmartThingsApiError, SmartThingsAuthError
from .const import CONF_DEVICE_ID, CONF_DEVICE_NAME, CONF_TOKEN, DOMAIN


class SamsungFamilyHubConfigFlow(
    config_entries.ConfigFlow,
    domain=DOMAIN,
):
    VERSION = 1

    def __init__(self) -> None:
        self._token: str | None = None
        self._devices: dict[str, str] = {}

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            api = SmartThingsApi(async_get_clientsession(self.hass), token)
            try:
                devices = await api.list_refrigerators()
            except SmartThingsAuthError:
                errors["base"] = "invalid_auth"
            except SmartThingsApiError:
                errors["base"] = "cannot_connect"
            else:
                if not devices:
                    errors["base"] = "no_refrigerators"
                else:
                    self._token = token
                    self._devices = {
                        device["deviceId"]: (
                            device.get("label")
                            or device.get("name")
                            or device["deviceId"]
                        )
                        for device in devices
                    }
                    return await self.async_step_device()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_TOKEN): str,
                }
            ),
            errors=errors,
        )

    async def async_step_device(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID]
            await self.async_set_unique_id(device_id)
            self._abort_if_unique_id_configured()
            name = self._devices[device_id]
            return self.async_create_entry(
                title=name,
                data={
                    CONF_TOKEN: self._token,
                    CONF_DEVICE_ID: device_id,
                    CONF_DEVICE_NAME: name,
                },
            )

        return self.async_show_form(
            step_id="device",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_ID): vol.In(self._devices),
                }
            ),
        )
