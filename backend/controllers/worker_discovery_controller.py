"""
Worker discovery controller for finding workers by location and category.
Handles worker search and profile retrieval endpoints.
"""

from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.worker_service import WorkerService


class WorkerDiscoveryController:
    """Controller for worker discovery endpoints"""
    
    @staticmethod
    # @jwt_required()
    def search_workers():
        """
        Search for workers by location and optional category.
        
        Query Parameters:
            lat (required): Customer latitude
            lng (required): Customer longitude
            category (optional): Service category filter
            radius_km (optional): Search radius in kilometers (default: 10)
            skip (optional): Number of results to skip (pagination, default: 0)
            limit (optional): Number of results to return (default: 20, max: 100)
        
        Returns:
            JSON with list of nearby workers
        """
        try:
            # Get query parameters
            latitude = request.args.get('lat', type=float)
            longitude = request.args.get('lng', type=float)
            category = request.args.get('category', default=None, type=str)
            radius_km = request.args.get('radius_km', default=10, type=float)
            skip = request.args.get('skip', default=0, type=int)
            limit = request.args.get('limit', default=20, type=int)
            
            # Validate required parameters
            if latitude is None or longitude is None:
                return jsonify({
                    'success': False,
                    'message': 'Latitude and longitude are required'
                }), 400
            
            # Validate ranges
            if not (-90 <= latitude <= 90):
                return jsonify({
                    'success': False,
                    'message': 'Invalid latitude. Must be between -90 and 90'
                }), 400
            
            if not (-180 <= longitude <= 180):
                return jsonify({
                    'success': False,
                    'message': 'Invalid longitude. Must be between -180 and 180'
                }), 400
            
            if radius_km <= 0 or radius_km > 100:
                radius_km = 10
            
            if limit > 100:
                limit = 100
            
            # Search workers
            total_count, workers = WorkerService.search_workers(
                latitude=latitude,
                longitude=longitude,
                category=category,
                radius_km=radius_km,
                skip=skip,
                limit=limit
            )
            
            return jsonify({
                'success': True,
                'message': 'Workers found',
                'data': {
                    'total_count': total_count,
                    'returned_count': len(workers),
                    'skip': skip,
                    'limit': limit,
                    'workers': workers
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error searching workers: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def get_worker_profile(worker_id):
        """
        Get detailed worker profile.
        
        Path Parameters:
            worker_id: User ID of the worker
        
        Returns:
            JSON with detailed worker profile
        """
        try:
            worker_profile = WorkerService.get_worker_by_id(worker_id)
            
            if not worker_profile:
                return jsonify({
                    'success': False,
                    'message': 'Worker not found'
                }), 404
            
            worker_data = worker_profile.to_dict(include_location=False)
            
            return jsonify({
                'success': True,
                'message': 'Worker profile retrieved',
                'data': worker_data
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving worker profile: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def get_categories():
        """
        Get all available worker service categories.
        
        Returns:
            JSON with list of categories
        """
        try:
            categories = WorkerService.get_all_categories()
            
            return jsonify({
                'success': True,
                'message': 'Categories retrieved',
                'data': {
                    'categories': categories,
                    'total_count': len(categories)
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving categories: {str(e)}'
            }), 500
