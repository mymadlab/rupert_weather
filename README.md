# Rupert Weather

Makes API calls to weather.gov API for the weather forcast.

- [Weather.gov API documentation](https://www.weather.gov/documentation/services-web-api)
- [Airnow API](https://docs.airnowapi.org/) - Air Quality
- [Google Pollen API](https://developers.google.com/maps/documentation/pollen) - Pollen Information
- [Nominatim](https://nominatim.org/) - Lattitude and Longitude

## Cache settings

Pass `cache_settings={"from_cache": True}` to `RupertWeather` to read cached
responses. The dictionary is optional, and omitted keys default to
`from_cache=False`, `to_cache=False`, and `cache_dir="cache"`.
The same cache settings are supported by `AirNow` and handled by the shared
`RupertAPIClient` base class.
Endpoint discovery uses a location-specific filename such as
`points_1.0_-2.0.json`. A legacy `points.json` must be renamed for the
corresponding coordinates before it can be read.
