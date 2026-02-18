# SugarCRM API Integration Script

This script automates calling SugarCRM APIs to retrieve packages and process them with a second API endpoint.

## Features

- OAuth2 authentication with SugarCRM
- Retrieve packages from a SugarCRM API endpoint
- Loop through each package and send requests to another API
- Automatically skips packages:
  - Created by Module Builder (`createdByModuleBuilder: true`)
  - Where `uninstallable` is `0` (not uninstallable)
  - Where `status` is `'staged'`
- Error handling and logging
- Results saved to text file

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Credentials

Copy the configuration template and update with your credentials:

```bash
cp config_template.py config.py
```

Then edit `config.py` and update:

```python
SUGARCRM_CONFIG = {
    "base_url": "https://your-instance.sugarcrm.com",
    "username": "your_username",
    "password": "your_password",
    "client_id": "sugar",
    "platform": "api"
}

# Update this to match your SugarCRM API version
API_VERSION = "v11_26"

API_ENDPOINTS = {
    "packages": "/Packages",
    "process": "/PackageProcess"
}
```

**Note:** `config.py` is ignored by git to protect your credentials.

### 3. Customize API Endpoints

Update the `API_ENDPOINTS` dictionary in `config.py`:

- **packages**: Endpoint to retrieve the array of packages
- **process**: Endpoint to process each package

## Usage

Run the script:

```bash
python sugarcrm_api_script.py
```

## Customization Points

### 1. Configuration File (config.py)
All settings are centralized in `config.py`:
- Base URL, credentials, OAuth settings
- API version (`API_VERSION`) - automatically used for all API calls
- API endpoint paths (relative paths without version prefix)
- Easy to update without modifying the main script

### 2. Packages API Endpoint
In `config.py`, modify the `packages` endpoint:
- Update the URL path (relative to `/rest/{API_VERSION}`)
- Modify `get_packages()` method for custom query parameters or response parsing

### 3. Process Package API Endpoint
In `config.py`, modify the `process` endpoint:
- Update the URL path (relative to `/rest/{API_VERSION}`)
- Modify `process_package()` method for custom HTTP method (GET, POST, PUT, PATCH) or payload structure

## Output

The script generates:
- Console output with progress indicators
- `sugarcrm_results.txt` - Detailed formatted results report with:
  - Summary statistics (total, skipped, failed, successful)
  - Individual details for successful packages only

## Notes

- The API version is configured via `API_VERSION` in config.py
- Endpoint paths in `API_ENDPOINTS` should be relative (e.g., `/Packages` not `/rest/v11_26/Packages`)
- The script automatically constructs full URLs: `{base_url}/rest/{API_VERSION}{endpoint}`
- For production use, consider moving credentials to environment variables
- Add rate limiting if processing large numbers of packages

## Example Output

```
============================================================
SugarCRM API Integration Script
============================================================

[1] Authenticating with SugarCRM...
✓ Authentication successful

[2] Retrieving packages...
✓ Retrieved 10 packages

[3] Processing 10 packages...

Processing 1/10...
  ✓ Processed package: Package A (ID: abc123)

Processing 2/10...
  ⊘ Skipped package: Package B (ID: def456) - Created by Module Builder

Processing 3/10...
  ⊘ Skipped package: Package C (ID: ghi789) - Not uninstallable

Processing 4/10...
  ⊘ Skipped package: Package D (ID: jkl012) - Status is staged

Processing 5/10...
  ✓ Processed package: Package E (ID: mno345)

...

============================================================
SUMMARY
============================================================
Total packages: 10
Skipped (Module Builder): 2
Skipped (Not Uninstallable): 1
Skipped (Status Staged): 1
Successful: 5
Failed: 1

✓ Results saved to 'sugarcrm_results.txt'
```

