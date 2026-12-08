# Network Connectivity Troubleshooting

> SYNTHETIC DEMONSTRATION DATA — Not affiliated with any real company.

## Symptoms
- Intermittent VPN disconnects
- Application cannot reach API endpoints
- Slow sync or timeout errors

## Basic Checks
1. Confirm local internet access in a browser.
2. Disable VPN temporarily and retest (if policy allows).
3. Check whether the issue occurs on wired and wireless networks.
4. Restart the network adapter and device.

## VPN Drops Every 10–15 Minutes
Common causes:
- Unstable Wi-Fi signal or power-saving adapter settings
- Conflicting security software inspecting tunnels
- MTU mismatch

Recommended steps:
1. Set wireless adapter power saving to **Maximum Performance**.
2. Update VPN client to the latest portal build.
3. Set MTU to 1400 and retest.
4. Collect connection logs and open a Network ticket if drops continue.

## Firewall Allow List
Allow outbound HTTPS (443) to:
- `api.demo-support.example`
- `cdn.demo-support.example`
- `vpn.demo-support.example`

## Support Scenario
Customer reports VPN disconnects at home. Agent guides adapter power settings and MTU change. Stability restored; ticket marked Resolved.
