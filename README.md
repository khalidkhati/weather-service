# Dockerized Weather Web Service (Flask)

A small weather web service built with Python (Flask) and Docker.  
It provides current weather information for a user-provided city using the Open-Meteo API.

## Weather API Used
- Open-Meteo (Geocoding + Forecast)

## Requirements
- Docker Desktop
- (Optional) Git

## Environment Variables
- None (this project uses Open-Meteo which does not require an API key)

## Endpoints
- GET /health -> service health check
- GET /weather?city=CityName -> returns weather data as JSON

## Build and Run with Docker

### 1) Build the image
```bash
docker build -t weather-service .
