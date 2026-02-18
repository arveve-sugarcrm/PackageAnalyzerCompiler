# Package Skip Conditions

The script automatically skips packages that meet any of the following conditions:

## 1. Created by Module Builder
- **Property**: `createdByModuleBuilder`
- **Condition**: When value is `true`
- **Reason**: These are system-generated packages that should not be processed
- **Skip Message**: "Created by Module Builder"

## 2. Not Uninstallable
- **Property**: `uninstallable`
- **Condition**: When value is `0` or falsy
- **Reason**: Packages that cannot be uninstalled should not be processed
- **Skip Message**: "Not uninstallable"

## 3. Staged Status
- **Property**: `status`
- **Condition**: When value is `'staged'`
- **Reason**: Packages in staged status should not be processed
- **Skip Message**: "Status is staged"

## Behavior

When a package is skipped:
1. A message is displayed in the console with the ⊘ symbol
2. The package is counted in the summary statistics
3. The package is NOT included in the detailed results output file
4. No API call is made to process the package

## Summary Output

The summary section shows:
- Total packages retrieved
- Skipped (Module Builder): count
- Skipped (Not Uninstallable): count
- Skipped (Status Staged): count
- Successful: count
- Failed: count

Only successful packages appear in the detailed results section of the output file.

