"""Retrieve and format air quality forecasts from the AirNow API."""
from typing import Optional

from beartype import beartype

from rupert_api_client import CacheSettings, RupertAPIClient


class GooglePollen(RupertAPIClient):
	"""Retrieve current google pollen forecasts for a geographic location."""

	@beartype
	def __init__(
		self,
		latitude: float,
		longitude: float,
		cache_settings: Optional[CacheSettings] = None,
		key: str = "",
		*,
		headers: Optional[dict[str, str]] = None,
	) -> None:
		"""Initialize the Google Pollen client.

		Args:
			latitude: Latitude for the requested location.
			longitude: Longitude for the requested location.
			cache_settings: Optional cache configuration containing ``from_cache``,
				``to_cache``, and ``cache_dir``.
			key: Google Pollen API key used for forecast requests.
			headers: Optional HTTP headers. The User-Agent defaults to
				``Mymadlab Weather: bryce@mymadlab.net``.
		"""

		self.key = key
		super().__init__(
			latitude=latitude,
			longitude=longitude,
			cache_settings=cache_settings,
			headers=headers,
		)

	def forcast(self) -> dict:
		"""Return current pollen forecasts grouped by date.

		Returns:
			A dictionary keyed by forecast date containing pollutant, AQI,
			category, action-day, and discussion values.
		"""

		raw_forecasts = self._get_data(f"https://pollen.googleapis.com/v1/forecast:lookup?key={self.key}&location.longitude={self.longitude}&location.latitude={self.latitude}&days=5", "forecast")
		forcasts = {}
		for forecast in raw_forecasts.get("dailyInfo", []):
			date_dict = forecast.get("date", {"year": 1977, "month": "01", "day": "01"})
			date = f"{date_dict.get('year','1977')}-{date_dict.get('month','01'):02d}-{date_dict.get('day','01'):02d}"
			forcasts[date] = forecast

		return raw_forecasts
