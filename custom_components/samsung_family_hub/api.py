from __future__ import annotations

from typing import Any

from aiohttp import ClientResponseError, ClientSession


class SmartThingsApiError(Exception):
    """Errore generico delle API SmartThings."""


class SmartThingsAuthError(SmartThingsApiError):
    """Token SmartThings non valido o senza permessi."""


class SmartThingsApi:
    def __init__(self, session: ClientSession, token: str) -> None:
        self._session = session
        self._headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json;charset=utf-8",
        }

    async def _request(
        self,
        method: str,
        path: str,
        *,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        try:
            async with self._session.request(
                method,
                f"https://api.smartthings.com/v1{path}",
                headers=self._headers,
                json=payload,
                timeout=30,
            ) as response:
                if response.status in (401, 403):
                    raise SmartThingsAuthError(
                        "Token non valido o privo dei permessi richiesti"
                    )
                response.raise_for_status()
                if response.status == 204:
                    return {}
                return await response.json()
        except SmartThingsAuthError:
            raise
        except (ClientResponseError, TimeoutError, ValueError) as err:
            raise SmartThingsApiError(str(err)) from err

    async def list_refrigerators(self) -> list[dict[str, Any]]:
        data = await self._request("GET", "/devices")
        result: list[dict[str, Any]] = []
        for device in data.get("items", []):
            device_type = str(device.get("deviceTypeName", "")).lower()
            ocf_type = str(device.get("ocf", {}).get("ocfDeviceType", "")).lower()
            if "refrigerator" in device_type or ocf_type == "oic.d.refrigerator":
                result.append(device)
        return result

    async def get_device(self, device_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/devices/{device_id}")

    async def get_status(self, device_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/devices/{device_id}/status")

    async def command(
        self,
        device_id: str,
        component: str,
        capability: str,
        command: str,
        arguments: list[Any] | None = None,
    ) -> None:
        payload = {
            "commands": [
                {
                    "component": component,
                    "capability": capability,
                    "command": command,
                    "arguments": arguments or [],
                }
            ]
        }
        await self._request(
            "POST",
            f"/devices/{device_id}/commands",
            payload=payload,
        )
