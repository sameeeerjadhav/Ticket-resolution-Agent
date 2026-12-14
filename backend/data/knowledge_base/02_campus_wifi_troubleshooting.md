# Campus Wi-Fi Troubleshooting

> SYNTHETIC DEMONSTRATION DATA — Fictional Sanjivani University IT guide.

## Networks
- **SU-Student**: students (802.1X / campus credentials)
- **SU-Staff**: faculty and staff
- **SU-Guest**: visitors (24-hour voucher from reception)

## Connect to SU-Student
1. Select **SU-Student**.
2. Enter SSO username (without `@sanjivani.edu` on some devices) and password.
3. Accept the campus certificate if prompted.
4. Open a browser and complete captive portal if shown.

## Common Problems
### Connected but no internet
1. Forget the network and reconnect.
2. Toggle airplane mode.
3. Set DNS to automatic.
4. On Windows, run Network Reset; on macOS, renew DHCP lease.

### Authentication failed
- Password recently changed? Re-enter the new SSO password.
- Device clock wrong? Enable automatic time.
- Too many devices: each student may register up to 3 devices.

### Hostel Wi-Fi drops every few minutes
1. Move closer to corridor access points.
2. Disable battery saver for Wi-Fi.
3. Prefer 5 GHz if available (`SU-Student-5G`).
4. If drops continue, create a Network ticket with room number and device MAC.

## Firewall Notes
Campus Wi-Fi blocks peer-to-peer file sharing and unapproved VPN clients. Use **SU-RemoteLab** VPN for approved lab software only.
