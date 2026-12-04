# .godmodule Package Format Specification

## Required Fields
- MODULE-ID: Unique identifier for the module.
- VERSION: Semantic version string.
- DESCRIPTION: Short description of the module's purpose.
- LICENSE: License type (e.g., MIT, Apache-2.0).
- SOURCECODE: Path or URL to source code.
- DEPENDENCIES: List of other modules this depends on.
- ARCHITECTURE: Target architecture (e.g., x86_64, ARMv7).
- HARDWARE_REQUIREMENTS: Hardware requirements for installation.
- OS_REQUIREMENTS: Operating system requirements.
- INSTALL_LOGIC: Steps/instructions to install the module.
- DEINSTALL_LOGIC: Steps/instructions to uninstall the module.
- UPDATE_LOGIC: How to update the module.
- TESTS: Testing strategy or status.
- SECURITY_INFO: Security considerations or notes.

## States
- AVAILABLE: Module is ready for distribution but not yet installed.
- INSTALLABLE: Module meets criteria but cannot be installed automatically.
- INSTALLED: Module has been successfully installed.
- ENABLED: Feature is enabled after installation.
- DISABLED: Module is disabled due to issues or configuration.
- UPDATED: Module has been updated.

## Example Entry
```yaml
MODULE-ID: cpu-detect
VERSION: 1.0.0
DESCRIPTION: Detects CPU hardware details.
LICENSE: MIT
SOURCECODE: hardware_detection.py
DEPENDENCIES: []
ARCHITECTURE: cross-platform
HARDWARE_REQUIREMENTS: None
OS_REQUIREMENTS: Windows, Linux, macOS
INSTALL_LOGIC: Run hardware_detection.py to populate profile.
DEINSTALL_LOGIC: Remove detection scripts.
UPDATE_LOGIC: Update detection logic as needed.
TESTS: None (prototypal).
SECURITY_INFO: No destructive changes.
```