# SugarCRM Configuration Template
# Copy this file to config.py and update with your actual credentials
# DO NOT commit config.py to version control!

SUGARCRM_CONFIG = {
    "base_url": "https://your-instance.sugarcrm.com",
    "username": "your_username",
    "password": "your_password",
    "client_id": "sugar",  # Default OAuth client ID
    "platform": "api"
}

# Update this to match your SugarCRM API version
API_VERSION = "v11_26"
# API Endpoints (update these based on your actual SugarCRM API structure)
API_ENDPOINTS = {
    "packages": "/Packages",  # Endpoint to get packages
    "process": "/PackageProcess"  # Endpoint to process packages
}

