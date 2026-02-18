"""
SugarCRM API Integration Script
This script authenticates with SugarCRM, retrieves packages from one API endpoint,
and then processes each package by sending requests to another API endpoint.
"""

import requests
from typing import Dict, List, Any

# Try to import from config.py, fallback to config_template.py
try:
    from config import SUGARCRM_CONFIG, API_ENDPOINTS, API_VERSION
except ImportError:
    from config_template import SUGARCRM_CONFIG, API_ENDPOINTS, API_VERSION
    print("Warning: Using config_template.py. Copy it to config.py and update with your credentials.")


class SugarCRMClient:
    """Client for interacting with SugarCRM REST API"""

    def __init__(self, base_url: str, username: str, password: str,
                 client_id: str = "sugar", platform: str = "api",
                 api_endpoints: Dict[str, str] = None, api_version: str = "v11_1"):
        """
        Initialize the SugarCRM client

        Args:
            base_url: Base URL of your SugarCRM instance (e.g., 'https://your-instance.sugarcrm.com')
            username: Your SugarCRM username
            password: Your SugarCRM password
            client_id: OAuth client ID (default: "sugar")
            platform: Platform identifier (default: "api")
            api_endpoints: Dictionary of API endpoints (default: None)
            api_version: SugarCRM API version (default: "v11_1")
        """
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.password = password
        self.client_id = client_id
        self.platform = platform
        self.api_endpoints = api_endpoints or {}
        self.api_version = api_version
        self.access_token = None
        self.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

    def authenticate(self) -> bool:
        """
        Authenticate with SugarCRM and obtain access token

        Returns:
            bool: True if authentication successful, False otherwise
        """
        auth_url = f"{self.base_url}/rest/{self.api_version}/oauth2/token"

        payload = {
            "grant_type": "password",
            "client_id": self.client_id,
            "username": self.username,
            "password": self.password,
            "platform": self.platform
        }

        try:
            response = requests.post(auth_url, json=payload)
            response.raise_for_status()

            data = response.json()
            self.access_token = data.get('access_token')

            # Update headers with access token
            self.headers['OAuth-Token'] = self.access_token

            print("✓ Authentication successful")
            return True

        except requests.exceptions.RequestException as e:
            print(f"✗ Authentication failed: {e}")
            return False

    def get_packages(self) -> List[Dict[str, Any]]:
        """
        Retrieve packages from the first API endpoint

        Returns:
            List of package dictionaries
        """
        # Get endpoint from config or use default
        endpoint = self.api_endpoints.get('packages', '/Packages')
        packages_url = f"{self.base_url}/rest/{self.api_version}{endpoint}"

        try:
            response = requests.get(packages_url, headers=self.headers)
            response.raise_for_status()

            data = response.json()
            packages = data.get('packages', [])

            print(f"✓ Retrieved {len(packages)} packages")
            return packages

        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to retrieve packages: {e}")
            return []

    def process_package(self, package: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single package by calling the second API endpoint

        Args:
            package: Package dictionary containing package data

        Returns:
            Response data from the API
        """
        package_id = package.get('id')
        package_name = package.get('name', 'Unknown')

        # Skip packages created by module builder
        if package.get('createdByModuleBuilder') is True:
            print(f"  ⊘ Skipped package: {package_name} (ID: {package_id}) - Created by Module Builder")
            return {"skipped": True, "reason": "createdByModuleBuilder"}

        # Skip packages where uninstallable is 0
        if not package.get('uninstallable'):
            print(f"  ⊘ Skipped package: {package_name} (ID: {package_id}) - Not uninstallable")
            return {"skipped": True, "reason": "uninstallable_is_0"}

        # Skip packages with status = 'staged'
        if package.get('status') == 'staged':
            print(f"  ⊘ Skipped package: {package_name} (ID: {package_id}) - Status is staged")
            return {"skipped": True, "reason": "status_staged"}

        # Get endpoint from config or use default
        endpoint_base = self.api_endpoints.get('process', '/ProcessAiRequest')
        process_url = f"{self.base_url}/rest/{self.api_version}{endpoint_base}"

        # Prepare payload for the processing API
        # Modify this based on what the second API expects
        payload = {
            "message": "Can you explain what this package does?",
            "packageData": package,

        }

        try:
            # Change to requests.post() or requests.put() if needed
            response = requests.post(process_url, headers=self.headers, json=payload)
            response.raise_for_status()

            result = response.json()
            print(f"  ✓ Processed package: {package_name} (ID: {package_id})")
            return result

        except requests.exceptions.RequestException as e:
            print(f"  ✗ Failed to process package {package_name} (ID: {package_id}): {e}")
            return {"error": str(e)}


def main():
    """Main execution function"""

    print("=" * 60)
    print("SugarCRM API Integration Script")
    print("=" * 60)

    # Initialize client with configuration from config file
    client = SugarCRMClient(
        base_url=SUGARCRM_CONFIG['base_url'],
        username=SUGARCRM_CONFIG['username'],
        password=SUGARCRM_CONFIG['password'],
        client_id=SUGARCRM_CONFIG.get('client_id', 'sugar'),
        platform=SUGARCRM_CONFIG.get('platform', 'api'),
        api_endpoints=API_ENDPOINTS,
        api_version=API_VERSION
    )

    # Step 1: Authenticate
    print("\n[1] Authenticating with SugarCRM...")
    if not client.authenticate():
        print("\n✗ Authentication failed. Please check your credentials.")
        return

    # Step 2: Get packages from first API
    print("\n[2] Retrieving packages...")
    packages = client.get_packages()

    if not packages:
        print("\n✗ No packages found or retrieval failed.")
        return

    # Step 3: Loop through packages and process each one
    print(f"\n[3] Processing {len(packages)} packages...")
    results = []

    for index, package in enumerate(packages, 1):
        print(f"\nProcessing {index}/{len(packages)}...")
        result = client.process_package(package)
        results.append({
            "package": package,
            "result": result
        })

    # Step 4: Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total packages: {len(results)}")

    skipped_module_builder = sum(1 for r in results if r["result"].get("reason") == "createdByModuleBuilder")
    skipped_uninstallable = sum(1 for r in results if r["result"].get("reason") == "uninstallable_is_0")
    skipped_staged = sum(1 for r in results if r["result"].get("reason") == "status_staged")
    skipped = skipped_module_builder + skipped_uninstallable + skipped_staged
    successful = sum(1 for r in results if "error" not in r["result"] and r["result"].get("skipped") is not True)
    failed = len(results) - successful - skipped

    print(f"Skipped (Module Builder): {skipped_module_builder}")
    print(f"Skipped (Not Uninstallable): {skipped_uninstallable}")
    print(f"Skipped (Status Staged): {skipped_staged}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    # Optional: Save results to file (excluding skipped and failed packages)
    successful_results = [item for item in results
                         if not item["result"].get("skipped") and "error" not in item["result"]]

    with open('sugarcrm_results.txt', 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("SugarCRM API Integration - Results Report\n")
        f.write("=" * 80 + "\n\n")

        f.write(f"Total packages retrieved: {len(results)}\n")
        f.write(f"Skipped (Module Builder): {skipped_module_builder}\n")
        f.write(f"Skipped (Not Uninstallable): {skipped_uninstallable}\n")
        f.write(f"Skipped (Status Staged): {skipped_staged}\n")
        f.write(f"Failed: {failed}\n")
        f.write(f"Successful: {successful}\n\n")

        f.write("=" * 80 + "\n")
        f.write("DETAILED RESULTS (Successful Packages Only)\n")
        f.write("=" * 80 + "\n\n")

        for index, item in enumerate(successful_results, 1):
            package = item["package"]
            result = item["result"]

            # Extract generated_text from response
            generated_text = result.get('data', {}).get('generated_text', 'N/A')

            f.write(f"[{index}] {package.get('name', 'Unknown')}\n")
            f.write(f"{generated_text}\n")
            f.write("\n" + "-" * 80 + "\n\n")

    print("\n✓ Results saved to 'sugarcrm_results.txt'")


if __name__ == '__main__':
    main()

