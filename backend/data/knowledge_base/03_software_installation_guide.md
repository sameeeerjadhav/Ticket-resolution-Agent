# Software Installation Guide

> SYNTHETIC DEMONSTRATION DATA — Not affiliated with any real company.

## Supported Platforms
- Windows 10/11 (64-bit)
- macOS 13+
- Ubuntu 22.04 LTS

## Standard Installation
1. Download the installer from the customer portal.
2. Verify checksum against the published SHA-256 value.
3. Run the installer with local administrator rights.
4. Accept the license and choose the install directory.
5. Complete setup and launch the application.
6. Sign in with portal credentials.

## Windows Error Code E-204
Error **E-204** means a required runtime component failed to install.
Mitigation:
1. Uninstall any previous demo client versions.
2. Install the latest Visual C++ Redistributable (synthetic package name: `DemoVCRedist`).
3. Reboot the machine.
4. Re-run the installer as administrator.
5. If E-204 persists, collect installer logs from `%LOCALAPPDATA%/DemoClient/logs` and escalate.

## Silent Installation
`DemoSetup.exe /quiet /norestart /log install.log`

## Post-install Validation
- Application launches without crash dialogs.
- Version matches portal release notes.
- Connectivity check to `api.demo-support.example` succeeds.
