"""
Worker discovery routes.
Handles endpoints for finding workers by location and category.
"""

from flask import Blueprint
from controllers.worker_discovery_controller import WorkerDiscoveryController

worker_discovery_bp = Blueprint('worker_discovery', __name__, url_prefix='/api/workers')

# GET /api/workers - Search workers by location and category
@worker_discovery_bp.route('', methods=['GET'])
def search_workers():
    return WorkerDiscoveryController.search_workers()

# GET /api/workers/<worker_id> - Get specific worker profile
@worker_discovery_bp.route('/<int:worker_id>', methods=['GET'])
def get_worker_profile(worker_id):
    return WorkerDiscoveryController.get_worker_profile(worker_id)

# GET /api/workers/categories - Get all available categories
@worker_discovery_bp.route('/categories/list', methods=['GET'])
def get_categories():
    return WorkerDiscoveryController.get_categories()
