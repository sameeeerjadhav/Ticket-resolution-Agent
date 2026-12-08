# Application Error Codes

> SYNTHETIC DEMONSTRATION DATA — Not affiliated with any real company.

| Code | Meaning | Recommended Action |
|------|---------|--------------------|
| E-101 | Invalid session token | Sign out/in; clear cached credentials |
| E-204 | Runtime component missing | Reinstall redistributable; see installation guide |
| E-305 | API timeout | Check network allow list and VPN stability |
| E-410 | Insufficient permissions | Ask admin to grant required role |
| E-512 | Local database corruption | Repair install; if unresolved, escalate |
| E-777 | Unknown critical failure | Collect logs and escalate immediately |

## Log Collection
Windows: `%LOCALAPPDATA%/DemoClient/logs`
macOS: `~/Library/Logs/DemoClient`
Linux: `~/.demo-client/logs`

Attach the latest `client.log` and `installer.log` when creating a ticket.

## Escalation Guidance
Escalate when:
- Error recurs after documented remediation
- Error code is E-512 or E-777
- Customer reports potential data loss
