"""Retrieve and format weather data from api.weather.gov."""
from datetime import datetime
from typing import Optional

from beartype import beartype

from rupert_api_client import CacheSettings, RupertAPIClient


class RupertWeather(RupertAPIClient):
	"""Retrieve forecasts and observation data for a geographic location."""

	@beartype
	def __init__(
		self,
		latitude: float,
		longitude: float,
		cache_settings: Optional[CacheSettings] = None,
		headers: Optional[dict[str, str]] = None,
	) -> None:
		"""Initialize the weather client and discover endpoint URLs.

		Args:
			latitude: Latitude for the requested location.
			longitude: Longitude for the requested location.
			cache_settings: Optional cache configuration containing ``from_cache``,
				``to_cache``, and ``cache_dir``.
			headers: Optional HTTP headers. The User-Agent defaults to
				``Mymadlab Weather: bryce@mymadlab.net``.
		"""

		super().__init__(
			latitude=latitude,
			longitude=longitude,
			cache_settings=cache_settings,
			headers=headers,
		)
		self.endpoint_data = None
		self.endpoint_data = self._get_forecast_points()

	@beartype
	def get_forecast(self) -> dict:
		"""Return daily forecasts grouped by date.

		Returns:
			A dictionary keyed by ISO date containing high and low temperatures,
			precipitation probability, and detailed period forecasts.
		"""
		forecast_data = self._get_data("forecast")
		days = {}
		for period in forecast_data.get("properties", {"periods": []}).get("periods", []):
			date = datetime.fromisoformat(period.get("startTime", "1977-01-01T00:00:00-00:01")).date()
			date_iso = date.isoformat()
			detailed_forecast = period.get("detailedForecast", "Error")
			period_name = period.get("name", "Error")
			probability_of_precipitation = period.get("probabilityOfPrecipitation", {}).get("value", "Error")
			if date_iso not in days:
				high = period.get("temperature", "Error")
				low = period.get("temperature", "Error")
				days[date_iso] = {
					"high": high,
					"low": low,
					"probability_of_precipitation": probability_of_precipitation,
					"detailed_forecasts": {
						period_name: {
							"detailed_forecast": detailed_forecast,
							"icon": period.get("icon", "Error")
						}
					}
				}
			else:
				days[date_iso]["detailed_forecasts"][period_name] = detailed_forecast
				if probability_of_precipitation > days[date_iso]["probability_of_precipitation"]:
					days[date_iso]["probability_of_precipitation"] = probability_of_precipitation
				if high > days[date_iso]["high"]:
					days[date_iso]["high"] = high
				if low < days[date_iso]["low"]:
					days[date_iso]["low"] = low
		return days

	@beartype
	def get_forecast_hourly(self) -> dict:
		"""Return hourly forecast values grouped by date and local time.

		Returns:
			A nested dictionary keyed by ISO date and hour.
		"""
		forecast_hourly = self._get_data("forecastHourly")
		days = {}
		for period in forecast_hourly.get("properties", {"periods": []}).get("periods", []):
			date = datetime.fromisoformat(period.get("startTime", "1977-01-01T00:00:00-00:01")).date()
			date_iso = date.isoformat()
			hour = datetime.fromisoformat(period.get("startTime", "1977-01-01T00:00:00-00:01")).strftime("%I:%M %p")
			if date_iso not in days:
				days[date_iso] = {}
			days[date_iso][hour] = {
					"probability_of_precipitation": period.get("probabilityOfPrecipitation", {}).get("value", "Error"),
					"temperature": period.get("temperature", "Error"),
					"icon": period.get("icon", "Error"),
					"wind_speed": period.get("windSpeed", "Error"),
					"wind_direction": period.get("windDirection", "Error"),
					"relative_humidity": period.get("relativeHumidity", {}).get("value", "Error"),
					"short_forecast": period.get("shortForecast", "Error")
				}

		return days

	@beartype
	def get_forecast_grid_data(self) -> dict:
		"""Retrieve the raw forecast grid data for the configured location.

		Returns:
			The forecast grid response as a dictionary.
		"""
		forecast_grid_data = self._get_data("forecastGridData")
		return forecast_grid_data

	@beartype
	def get_observation_stations(self) -> dict:
		"""Retrieve observation stations associated with the configured location.

		Returns:
			The observation station response as a dictionary.
		"""
		observation_stations = self._get_data("observationStations")
		return observation_stations

	@beartype
	def _get_forecast_points(self) -> dict:
		"""Retrieve and return forecast endpoint metadata for the location.

		Returns:
			The ``properties`` object containing endpoint URLs, or an error
			dictionary when those properties are unavailable.
		"""
		url = f'https://api.weather.gov/points/{self.latitude},{self.longitude}'
		cache_key = f'points_{self.latitude}_{self.longitude}'
		results = self._get_data(url, cache_key)
		return results.get("properties", {"Error": "Forecast endpoint properties not found"})

	@beartype
	def _get_data(self, url_name: str, cache_key: Optional[str] = None) -> dict:
		"""Retrieve weather data from a discovered endpoint or cache.

		Args:
			url_name: Endpoint key or complete URL to retrieve.
			cache_key: Optional cache filename without the ``.json`` extension.

		Returns:
			Weather data as a dictionary.
		"""
		if self.endpoint_data is None:
			url = url_name
		else:
			url = self.endpoint_data.get(url_name, url_name)
		filename = url_name if cache_key is None else cache_key
		return super()._get_data(url, filename)

	@beartype
	def _get_periods(self, forecast_data: dict) -> list:
		"""Extract forecast periods from an API response.

		Args:
			forecast_data: Raw response data containing a ``properties.periods`` list.

		Returns:
			The forecast period dictionaries, or an error period when unavailable.
		"""
		error_dict = {"periods": [{"name": "Error"}]}
		forecast_periods = []
		for period in forecast_data.get("properties", error_dict).get("periods", error_dict["periods"]):
			forecast_periods.append(period)
		return forecast_periods
