"""Retrieve and format pollen	forecasts from the Ambee API."""
from datetime import datetime
from typing import Optional

from beartype import beartype

from rupert_api_client import CacheSettings, RupertAPIClient


class AmbeeData(RupertAPIClient):
	"""Retrieve current Ambee air quality forecasts for a geographic location."""

	@beartype
	def __init__(
		self,
		latitude: float,
		longitude: float,
		cache_settings: Optional[CacheSettings] = None,
		headers: Optional[dict[str, str]] = None,
	) -> None:
		"""Initialize the Ambee data client.

		Args:
			latitude: Latitude for the requested location.
			longitude: Longitude for the requested location.
			cache_settings: Optional cache configuration containing ``from_cache``,
				``to_cache``, and ``cache_dir``.
			key: Ambee API key used for forecast requests.
			headers: Optional HTTP headers. The User-Agent defaults to
				``Mymadlab Weather: bryce@mymadlab.net``.
		"""

		super().__init__(
			latitude=latitude,
			longitude=longitude,
			cache_settings=cache_settings,
			headers=headers,
		)     

	def pollen_forecast_120hrs(self) -> dict:
		"""Return 120-hour pollen forecasts grouped by date.

		Returns:
			A dictionary keyed by forecast date containing pollutant, AQI,
			category, action-day, and discussion values.
		"""

		raw_forecasts = self._get_data(f"https://api.ambeedata.com/v3/pollen/forecast/120hrs?lat={self.latitude}&lng={self.longitude}", "pollen_forecast_120hrs")

		days = {}
		for period in raw_forecasts.get("data", []):
			date = datetime.fromisoformat(period.get("timestamp", "1977-01-01T00:00:00.000Z")).date()
			date_iso = date.isoformat()
			hour = datetime.fromisoformat(period.get("timestamp", "1977-01-01T00:00:00.000Z")).strftime("%I:%M %p")
			if date_iso not in days:
				days[date_iso] = {}
			days[date_iso][hour] = {
				"species": period.get("Species"),
				"risk": period.get("Risk"),
				"count": period.get("Count")
			}

		return days
