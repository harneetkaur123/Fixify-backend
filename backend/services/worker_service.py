"""
Worker discovery service for finding workers by location and category.
Implements Haversine distance calculation for location-based search.
"""

from math import radians, cos, sin, asin, sqrt
from database.db import db
from models.worker_profile import WorkerProfile
from models.user import User
from sqlalchemy import and_


class LocationService:
    """Service for location-based calculations and queries"""
    
    # Earth's radius in kilometers
    EARTH_RADIUS_KM = 6371
    
    @staticmethod
    def haversine_distance(lat1, lng1, lat2, lng2):
        """
        Calculate the great circle distance between two points 
        on the earth (specified in decimal degrees).
        
        Args:
            lat1, lng1: Customer latitude and longitude
            lat2, lng2: Worker latitude and longitude
            
        Returns:
            Distance in kilometers
        """
        try:
            # Convert decimal degrees to radians
            lat1_rad = radians(float(lat1))
            lng1_rad = radians(float(lng1))
            lat2_rad = radians(float(lat2))
            lng2_rad = radians(float(lng2))
            
            # Haversine formula
            dlng = lng2_rad - lng1_rad
            dlat = lat2_rad - lat1_rad
            a = sin(dlat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlng / 2) ** 2
            c = 2 * asin(sqrt(a))
            distance = LocationService.EARTH_RADIUS_KM * c
            
            return round(distance, 2)
        except (TypeError, ValueError):
            return None
    
    @staticmethod
    def get_workers_by_location(latitude, longitude, radius_km=10):
        """
        Get all workers within a specified radius from given location.
        Uses Haversine formula for accurate distance calculation.
        
        Args:
            latitude: Customer latitude
            longitude: Customer longitude
            radius_km: Search radius in kilometers (default 10)
            
        Returns:
            List of (worker_profile, distance) tuples sorted by distance
        """
        try:
            # Query all available workers with location data
            workers = WorkerProfile.query.filter(
                and_(
                    WorkerProfile.is_available == True,
                    WorkerProfile.latitude != None,
                    WorkerProfile.longitude != None,
                    WorkerProfile.user.has(User.is_verified == True)
                )
            ).all()
            
            # Calculate distance and filter
            nearby_workers = []
            for worker in workers:
                distance = LocationService.haversine_distance(
                    latitude,
                    longitude,
                    worker.latitude,
                    worker.longitude
                )
                
                if distance is not None and distance <= radius_km:
                    nearby_workers.append((worker, distance))
            
            # Sort by distance
            nearby_workers.sort(key=lambda x: x[1])
            
            return nearby_workers
        
        except Exception as e:
            return []
    
    @staticmethod
    def get_workers_by_location_and_category(latitude, longitude, category, radius_km=10):
        """
        Get workers by location and service category.
        
        Args:
            latitude: Customer latitude
            longitude: Customer longitude
            category: Service category (e.g., 'plumber', 'electrician')
            radius_km: Search radius in kilometers
            
        Returns:
            List of (worker_profile, distance) tuples sorted by distance
        """
        try:
            # Query workers by category and availability
            workers = WorkerProfile.query.filter(
                and_(
                    WorkerProfile.category.ilike(category),
                    WorkerProfile.is_available == True,
                    WorkerProfile.latitude != None,
                    WorkerProfile.longitude != None,
                    WorkerProfile.user.has(User.is_verified == True)
                )
            ).all()
            
            # Calculate distance and filter
            nearby_workers = []
            for worker in workers:
                distance = LocationService.haversine_distance(
                    latitude,
                    longitude,
                    worker.latitude,
                    worker.longitude
                )
                
                if distance is not None and distance <= radius_km:
                    nearby_workers.append((worker, distance))
            
            # Sort by distance, then by rating
            nearby_workers.sort(key=lambda x: (x[1], -x[0].rating_avg))
            
            return nearby_workers
        
        except Exception as e:
            return []


class WorkerService:
    """Service for worker-related operations"""
    
    @staticmethod
    def search_workers(latitude, longitude, category=None, radius_km=10, skip=0, limit=20):
        """
        Search for workers with optional filtering.
        
        Args:
            latitude: Customer latitude
            longitude: Customer longitude
            category: Service category (optional)
            radius_km: Search radius in kilometers
            skip: Number of results to skip (pagination)
            limit: Number of results to return
            
        Returns:
            Tuple of (total_count, workers_with_distance)
        """
        try:
            if category:
                # Search with category filter
                nearby_workers = LocationService.get_workers_by_location_and_category(
                    latitude, longitude, category, radius_km
                )
            else:
                # Search all categories
                nearby_workers = LocationService.get_workers_by_location(
                    latitude, longitude, radius_km
                )
            
            total_count = len(nearby_workers)
            
            # Apply pagination
            paginated_workers = nearby_workers[skip:skip + limit]
            
            # Convert to list with distance included
            result = [
                {
                    'worker': worker.to_dict(include_location=False),
                    'distance_km': distance
                }
                for worker, distance in paginated_workers
            ]
            
            return total_count, result
        
        except Exception as e:
            return 0, []
    
    @staticmethod
    def get_worker_by_id(worker_id):
        """
        Get detailed worker profile by worker user ID.
        
        Args:
            worker_id: User ID of the worker
            
        Returns:
            WorkerProfile object or None
        """
        try:
            worker_profile = WorkerProfile.query.filter(
                and_(
                    WorkerProfile.user_id == worker_id,
                    WorkerProfile.user.has(User.is_verified == True)
                )
            ).first()
            
            return worker_profile
        except Exception as e:
            return None
    
    @staticmethod
    def get_all_categories():
        """
        Get all unique service categories.
        
        Returns:
            List of category names
        """
        try:
            categories = db.session.query(WorkerProfile.category).distinct().filter(
                WorkerProfile.user.has(User.is_verified == True),
                WorkerProfile.category != None
            ).all()
            
            return [cat[0] for cat in categories if cat[0]]
        except Exception as e:
            return []
    
    @staticmethod
    def create_or_update_worker_profile(user_id, category, bio, hourly_rate, 
                                       latitude=None, longitude=None, address=None):
        """
        Create or update a worker profile.
        
        Args:
            user_id: User ID of the worker
            category: Service category
            bio: Worker biography
            hourly_rate: Hourly service rate
            latitude: Worker's latitude
            longitude: Worker's longitude
            address: Worker's address
            
        Returns:
            Tuple of (success, message, worker_profile)
        """
        try:
            worker_profile = WorkerProfile.query.filter_by(user_id=user_id).first()
            
            if worker_profile:
                # Update existing profile
                worker_profile.category = category
                worker_profile.bio = bio
                worker_profile.hourly_rate = hourly_rate
                if latitude is not None:
                    worker_profile.latitude = latitude
                if longitude is not None:
                    worker_profile.longitude = longitude
                if address is not None:
                    worker_profile.address = address
                
                message = "Worker profile updated successfully"
            else:
                # Create new profile
                worker_profile = WorkerProfile(
                    user_id=user_id,
                    category=category,
                    bio=bio,
                    hourly_rate=hourly_rate,
                    latitude=latitude,
                    longitude=longitude,
                    address=address
                )
                db.session.add(worker_profile)
                message = "Worker profile created successfully"
            
            db.session.commit()
            return True, message, worker_profile
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}", None
    
    @staticmethod
    def update_worker_availability(user_id, is_available):
        """
        Update worker availability status.
        
        Args:
            user_id: User ID of the worker
            is_available: Availability status (True/False)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            worker_profile = WorkerProfile.query.filter_by(user_id=user_id).first()
            if not worker_profile:
                return False, "Worker profile not found"
            
            worker_profile.is_available = is_available
            db.session.commit()
            
            return True, "Availability updated"
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def update_worker_location(user_id, latitude, longitude):
        """
        Update worker's location coordinates.
        
        Args:
            user_id: User ID of the worker
            latitude: New latitude
            longitude: New longitude
            
        Returns:
            Tuple of (success, message)
        """
        try:
            worker_profile = WorkerProfile.query.filter_by(user_id=user_id).first()
            if not worker_profile:
                return False, "Worker profile not found"
            
            worker_profile.latitude = latitude
            worker_profile.longitude = longitude
            db.session.commit()
            
            return True, "Location updated"
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}"
