"""
Shared functionality for Rupert API clients.
"""
import json
import os
from typing import Optional, TypedDict

import requests

from beartype import beartype


class CacheSettings(TypedDict, total=False):
	"""Optional settings for reading and writing cached API responses."""

	from_cache: bool
	to_cache: bool
	cache_dir: str


class RupertAPIClient:
	"""Base class for Rupert API clients."""

	@beartype
	def __init__(
		self,
		latitude: float,
		longitude: float,
		user_agent: str,
		cache_settings: Optional[CacheSettings] = None,
	) -> None:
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

	@beartype
	def _get_data(self, url: str, cache_key: Optional[str] = None) -> dict | list:
		"""Retrieve API data from cache or make an HTTP request."""
		filename = url if cache_key is None else cache_key
		if self.from_cache:
			return self._get_data_from_cache(filename)

		response = requests.get(
			url,
			headers={"User-Agent": self.user_agent},
			timeout=(3.05, 30),
		)
		response.raise_for_status()

		data = response.json()
		if self.to_cache:
			self._out_to_cache(filename, data)
		return data

	@beartype
	def _get_data_from_cache(self, filename: str) -> dict | list:
		"""Load an API response from a cached JSON file."""
		with open(f"{self.cache_dir}/{filename}.json", "r") as file:
			return json.load(file)

	@beartype
	def _out_to_cache(self, filename: str, data: dict | list) -> None:
		"""Save an API response to a cached JSON file."""
		os.makedirs(self.cache_dir, exist_ok=True)
		with open(f"{self.cache_dir}/{filename}.json", "w") as file:
			json.dump(data, file, indent=2)
			file.write("\n")
