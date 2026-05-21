"""Unit tests for geo utility module."""

import pytest
import math
from src.utils.geo import haversine_distance, is_within_radius


@pytest.mark.unit
@pytest.mark.geo
class TestGeoUtils:
    """Test suite for geolocation utilities."""

    def test_haversine_distance_same_location(self):
        """Test distance between identical coordinates is zero."""
        distance = haversine_distance(37.7749, -122.4194, 37.7749, -122.4194)
        assert distance == 0

    def test_haversine_distance_known_distance(self):
        """Test distance calculation with known locations."""
        # SF to LA is approximately 559 km
        sf_lat, sf_lng = 37.7749, -122.4194
        la_lat, la_lng = 34.0522, -118.2437
        
        distance = haversine_distance(sf_lat, sf_lng, la_lat, la_lng)
        
        # Allow 10% margin of error
        assert 500 < distance < 600

    def test_haversine_distance_short_distance(self):
        """Test short distance calculation (< 1 km)."""
        # Two points very close together in SF
        lat1, lng1 = 37.7749, -122.4194
        lat2, lng2 = 37.7750, -122.4195
        
        distance = haversine_distance(lat1, lng1, lat2, lng2)
        
        # Should be less than 1 km
        assert distance < 1

    def test_haversine_distance_medium_distance(self):
        """Test medium distance calculation."""
        # SF downtown to SF airport (~20 km)
        downtown_lat, downtown_lng = 37.7749, -122.4194
        airport_lat, airport_lng = 37.6213, -122.3790
        
        distance = haversine_distance(downtown_lat, downtown_lng, airport_lat, airport_lng)
        
        # Should be around 15-20 km
        assert 15 < distance < 25

    def test_haversine_distance_long_distance(self):
        """Test long distance calculation."""
        # SF to NYC is approximately 4,130 km
        sf_lat, sf_lng = 37.7749, -122.4194
        nyc_lat, nyc_lng = 40.7128, -74.0060
        
        distance = haversine_distance(sf_lat, sf_lng, nyc_lat, nyc_lng)
        
        # Allow margin of error
        assert 4000 < distance < 4300

    def test_haversine_distance_across_date_line(self):
        """Test distance calculation across international date line."""
        # Tokyo to Hawaii
        tokyo_lat, tokyo_lng = 35.6762, 139.6503
        hawaii_lat, hawaii_lng = 21.3099, -157.8581
        
        distance = haversine_distance(tokyo_lat, tokyo_lng, hawaii_lat, hawaii_lng)
        
        # Should be a valid positive number
        assert distance > 0
        assert distance < 10000  # Less than halfway around Earth

    def test_haversine_distance_equator(self):
        """Test distance along equator."""
        lat1, lng1 = 0, 0
        lat2, lng2 = 0, 1  # 1 degree longitude at equator
        
        distance = haversine_distance(lat1, lng1, lat2, lng2)
        
        # 1 degree at equator is about 111 km
        assert 100 < distance < 120

    def test_haversine_distance_pole_to_pole(self):
        """Test distance from north to south pole."""
        north_lat, north_lng = 90, 0
        south_lat, south_lng = -90, 0
        
        distance = haversine_distance(north_lat, north_lng, south_lat, south_lng)
        
        # Half of Earth's circumference (~20,000 km)
        assert 19000 < distance < 21000

    def test_is_within_radius_inside(self):
        """Test points within radius."""
        # Two close points
        lat1, lng1 = 37.7749, -122.4194
        lat2, lng2 = 37.7750, -122.4195
        
        # Within 200 meters
        assert is_within_radius(lat1, lng1, lat2, lng2, 200) is True

    def test_is_within_radius_outside(self):
        """Test points outside radius."""
        # SF to LA
        sf_lat, sf_lng = 37.7749, -122.4194
        la_lat, la_lng = 34.0522, -118.2437
        
        # 1000 meters (1 km) - definitely outside
        assert is_within_radius(sf_lat, sf_lng, la_lat, la_lng, 1000) is False

    def test_is_within_radius_exact_boundary(self):
        """Test points exactly at radius boundary."""
        lat1, lng1 = 37.7749, -122.4194
        lat2, lng2 = 37.7750, -122.4194
        
        # Calculate actual distance
        distance_km = haversine_distance(lat1, lng1, lat2, lng2)
        distance_m = distance_km * 1000
        
        # At boundary should be True
        assert is_within_radius(lat1, lng1, lat2, lng2, distance_m) is True
        
        # Just outside should be False
        assert is_within_radius(lat1, lng1, lat2, lng2, distance_m - 1) is False

    def test_is_within_radius_same_location(self):
        """Test same location is always within radius."""
        lat, lng = 37.7749, -122.4194
        
        assert is_within_radius(lat, lng, lat, lng, 0) is True
        assert is_within_radius(lat, lng, lat, lng, 100) is True

    def test_is_within_radius_typical_checkin(self):
        """Test typical check-in radius (200m)."""
        # Create two points about 150m apart
        lat1, lng1 = 37.7749, -122.4194
        lat2, lng2 = 37.7751, -122.4196
        
        # Should be within 200m check-in radius
        assert is_within_radius(lat1, lng1, lat2, lng2, 200) is True

    def test_is_within_radius_nearby_jobs(self):
        """Test nearby jobs radius (25km = 25000m)."""
        # SF downtown to SF airport (~20km)
        downtown_lat, downtown_lng = 37.7749, -122.4194
        airport_lat, airport_lng = 37.6213, -122.3790
        
        # Should be within 25km
        assert is_within_radius(downtown_lat, downtown_lng, airport_lat, airport_lng, 25000) is True
        
        # Should be outside 10km
        assert is_within_radius(downtown_lat, downtown_lng, airport_lat, airport_lng, 10000) is False

    def test_haversine_returns_float(self):
        """Test haversine returns float type."""
        distance = haversine_distance(37.7749, -122.4194, 37.7750, -122.4195)
        assert isinstance(distance, float)

    def test_is_within_radius_returns_bool(self):
        """Test is_within_radius returns boolean."""
        result = is_within_radius(37.7749, -122.4194, 37.7750, -122.4195, 1000)
        assert isinstance(result, bool)
