"""

Description: Rupert module for retrieving air quality data.
"""
import json
import os
from typing import Optional, TypedDict

import requests

from beartype import beartype

class CacheSettings(TypedDict, total=False):
	"""Optional settings for reading and writing cached air quality responses."""

	from_cache: bool
	to_cache: bool
	cache_dir: str

class AirNow():
	"""
		Description: Air Now Class
	"""
	@beartype
	def __init__(
		self, latitude: float, longitude: float, user_agent: str, cache_settings: Optional[CacheSettings] = None, api_key: str = ""
	) -> None:
		"""
		Initialize the air quality client with cache settings and the default location.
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
		self.api_key = api_key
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

	def current_forcast(self) -> dict:
		"""
		Retrieve the current air quality forecasts.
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

  ########################
  ## Private methods
	########################

	@beartype
	def _get_data(self, url: str, cache_key: Optional[str] = None) -> list:
		"""
		Retrieve air quality data from the API or cache.
		Args:
			url_name: Endpoint name or URL to retrieve.
			cache_key: Cache filename without an extension; defaults to url_name.
		Returns:
			Air quality data as a list.
		"""
		filename = url if cache_key is None else cache_key
		if self.from_cache:
			return self.__get_test_data(filename)
		else:
			response = requests.get(url, headers={'User-Agent': self.user_agent})
			response.raise_for_status()

		data = response.json()
		if self.to_cache:
			self.__out_to_cache(filename, data)
		return data

	@beartype
	def __get_test_data(self, filename: str) -> list:
		"""
		Load air quality data from a cached JSON file.
		Args:
			filename: Cache filename without the .json extension.
		Returns:
			Cached air quality data as a list.
		"""
		with open(f'{self.cache_dir}/{filename}.json', "r") as file:
			return json.load(file)
   
	@beartype
	def __out_to_cache(self, filename: str, data: list) -> None:
		"""
		Save air quality data to a cached JSON file.
		Args:
			filename: Cache filename without the .json extension.
			data: Air quality data to save.
		"""
		os.makedirs(self.cache_dir, exist_ok=True)
		with open(f'{self.cache_dir}/{filename}.json', "w") as file:
			json.dump(data, file, indent=2)
			file.write("\n")