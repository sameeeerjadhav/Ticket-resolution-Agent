# Lab Software Installation Guide

> SYNTHETIC DEMONSTRATION DATA — Fictional Northbridge Campus IT guide.

## Supported Platforms
- Windows 10/11 (lab image)
- Campus lab VMs via remote desktop
- Limited macOS packages for approved courses

## Standard Install
1. Download packages only from https://software.northbridge.edu.
2. Sign in with SSO.
3. Install with local admin rights if required by the course.
4. Activate using the campus license server (`license.northbridge.edu`).

## Error Code E-204
Means a required runtime component failed.
1. Uninstall previous course software versions.
2. Install `CampusVCRedist` from the software portal.
3. Reboot.
4. Retry installation.
5. If E-204 persists, attach installer logs and escalate.

## Remote Lab Access
Use **NB-RemoteLab** VPN, then connect to the assigned lab VM. VPN drops every 10–15 minutes are often fixed by setting MTU to 1400 and disabling Wi-Fi power saving.
