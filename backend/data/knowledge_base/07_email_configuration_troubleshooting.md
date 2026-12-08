# Email Configuration Troubleshooting

> SYNTHETIC DEMONSTRATION DATA — Not affiliated with any real company.

## Supported Clients
Outlook, Apple Mail, Thunderbird, and mobile IMAP clients.

## Recommended IMAP Settings
- Incoming server: `imap.demo-support.example`
- Port: 993 (SSL/TLS)
- Outgoing server: `smtp.demo-support.example`
- Port: 465 (SSL) or 587 (STARTTLS)
- Authentication: normal password / app password

## Sync Not Updating
1. Confirm credentials and app password validity.
2. Remove and re-add the account profile.
3. Check that the client is not offline.
4. Verify folder subscription includes Inbox/Sent/Drafts.
5. If sync is delayed by hours, collect client logs and open an Email ticket.

## Common Error: AUTHENTICATIONFAILED
Usually caused by an expired app password or MFA policy change.
Generate a new app password in **Account > Security > App Passwords**.

## Support Scenario
Customer reports Outlook IMAP folders outdated by hours. Agent validates settings, regenerates app password, and re-adds profile. Sync restored.
