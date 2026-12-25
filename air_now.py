"""Retrieve and format air quality forecasts from the AirNow API."""
from typing import Optional

from beartype import beartype

from rupert_api_client import CacheSettings, RupertAPIClient


class AirNow(RupertAPIClient):
	"""Retrieve current air quality forecasts for a geographic location."""

	@beartype
	def __init__(
		self,
		latitude: float,
		longitude: float,
		cache_settings: Optional[CacheSettings] = None,
		api_key: str = "",
		headers: Optional[dict[str, str]] = None,
	) -> None:
		"""Initialize the AirNow client.

		Args:
			latitude: Latitude for the requested location.
			longitude: Longitude for the requested location.
			cache_settings: Optional cache configuration containing ``from_cache``,
				``to_cache``, and ``cache_dir``.
			api_key: AirNow API key used for forecast requests.
			headers: Optional HTTP headers. The User-Agent defaults to
				``Mymadlab Weather: bryce@mymadlab.net``.
		"""

		self.api_key = api_key
		super().__init__(
			latitude=latitude,
			longitude=longitude,
			cache_settings=cache_settings,
			headers=headers,
		)

	def current_forcast(self) -> dict:
		"""Return current air quality forecasts grouped by date.

		Returns:
			A dictionary keyed by forecast date containing pollutant, AQI,
			category, action-day, and discussion values.
		"""
		raw_forecasts = self._get_data(f"https://www.airnowapi.org/aq/forecast/current/?format=application/json&latitude={self.latitude}&longitude={self.longitude}&API_KEY={self.api_key}", "forecast_current")
		forecasts = {}
		for forecast in raw_forecasts:
			date = forecast.get("dateValid", "1977-01-01")
			parameterName = forecast.get("parameterName", "unknown")
			aqi = forecast.get("aqi", -2)
			categoryNumber = forecast.get("categoryNumber", -2)
			categoryName = forecast.get("categoryName", "unknown")
			actionDay = forecast.get("actionDay", False)
			discussion = forecast.get("discussion", "none")
			forecasts[date] = {
				"parameterName": parameterName,
				"aqi": aqi,
				"categoryNumber": categoryNumber,
				"categoryName": categoryName,
				"actionDay": actionDay,
				"discussion": discussion
			}
		return forecasts
