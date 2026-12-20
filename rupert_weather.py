"""

Description: Rupert module for retrieving weather data.
"""
import json
import os
from datetime import datetime
from typing import Optional, TypedDict

import requests

from beartype import beartype

class CacheSettings(TypedDict, total=False):
	"""Optional settings for reading and writing cached weather responses."""

	from_cache: bool
	to_cache: bool
	cache_dir: str

class RupertWeather():
	"""
		Description: Rupert Weather Class
	"""
	@beartype
	def __init__(
		self, latitude: float, longitude: float, user_agent: str, cache_settings: Optional[CacheSettings] = None
	) -> None:
		"""
		Initialize the weather client with cache settings and the default location.
		Args:
			cache_settings: Optional dictionary with the following keys:
				from_cache: Load responses from cache instead of making requests (default False).
				to_cache: Save responses to cache after making requests (default False).
				cache_dir: Directory for cached JSON files (default "cache").
		"""

		settings: CacheSettings = {} if cache_settings is None else cache_settings
		self.from_cache = settings.get("from_cache", False)
		self.to_cache = settings.get("to_cache", False)
		self.cache_dir = settings.get("cache_dir", "cache")
		for key, value, expected in (
			("from_cache", self.from_cache, bool),
			("to_cache", self.to_cache, bool),
			("cache_dir", self.cache_dir, str),
		):
			if not isinstance(value, expected):
				raise TypeError(f"cache_settings[{key!r}] must be {expected.__name__}")

		self.latitude = latitude
		self.longitude = longitude
		self.user_agent = user_agent
		self.endpoint_data = None
		self.endpoint_data = self._get_forecast_points()

	@beartype
	def get_forecast(self) -> dict:
		"""
		Retrieve the weather forecast.
		"""
		forecast_data = self._get_data("forecast")
		days = {}
		for period in forecast_data.get("properties", {"periods": []}).get("periods", []):
			date = datetime.fromisoformat(period.get("startTime", "1977-01-01T00:00:00-00:01")).date()
			date_iso = date.isoformat()
			detailed_forecast = period.get("detailedForecast", "Error")
			period_name = period.get("name", "Error")
			probability_of_precipitation = period.get("probabilityOfPrecipitation", {}).get("value", "Error")
			if date not in days:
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
		"""
		Retrieve the hourly weather forecast.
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
		"""
		Retrieve the forecast grid data.
		"""
		forecast_grid_data = self._get_data("forecastGridData")
		return forecast_grid_data

	@beartype
	def get_observation_stations(self) -> dict:
		"""
		Retrieve the observation stations.
		"""
		observation_stations = self._get_data("observationStations")
		return observation_stations


  ########################
  ## Private methods
	########################

	@beartype
	def _get_forecast_points(self) -> dict:
		"""
		Retrieve forecast endpoint URLs for the configured location.
		"""
		url = f'https://api.weather.gov/points/{self.latitude},{self.longitude}'
		cache_key = f'points_{self.latitude}_{self.longitude}'
		results = self._get_data(url, cache_key)
		return results.get("properties", {"Error": "Forecast endpoint properties not found"})

	@beartype
	def _get_data(self, url_name: str, cache_key: Optional[str] = None) -> dict:
		"""
		Retrieve weather data from the API or cache.
		Args:
			url_name: Endpoint name or URL to retrieve.
			cache_key: Cache filename without an extension; defaults to url_name.
		Returns:
			Weather data as a dictionary.
		"""
		filename = url_name if cache_key is None else cache_key
		if self.from_cache:
			return self.__get_data_from_cache(filename)
		else:
			if self.endpoint_data is None:
				url = url_name
			else:
				url = self.endpoint_data.get(url_name, url_name)
			response = requests.get(url, headers={'User-Agent': self.user_agent})
			response.raise_for_status()

		data = response.json()
		if self.to_cache:
			self.__out_to_cache(filename, data)
		return data

	@beartype
	def _get_periods(self, forecast_data: dict) -> list:
		error_dict = {"periods": [{"name": "Error"}]}
		forecast_periods = []
		for period in forecast_data.get("properties", error_dict).get("periods", error_dict["periods"]):
			forecast_periods.append(period)
		return forecast_periods

	@beartype
	def __get_data_from_cache(self, filename: str) -> dict:
		"""
		Load weather data from a cached JSON file.
		Args:
			filename: Cache filename without the .json extension.
		Returns:
			Cached weather data as a dictionary.
		"""
		with open(f'{self.cache_dir}/{filename}.json', "r") as file:
			return json.load(file)
   
	@beartype
	def __out_to_cache(self, filename: str, data: dict) -> None:
		"""
		Save weather data to a cached JSON file.
		Args:
			filename: Cache filename without the .json extension.
			data: Weather data to save.
		"""
		os.makedirs(self.cache_dir, exist_ok=True)
		with open(f'{self.cache_dir}/{filename}.json', "w") as file:
			json.dump(data, file, indent=2)
			file.write("\n")