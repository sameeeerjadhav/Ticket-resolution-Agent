# Student Email Configuration

> SYNTHETIC DEMONSTRATION DATA — Fictional Northbridge Campus IT guide.

## Address Format
`firstname.lastname@northbridge.edu` (or assigned alias in the student portal).

## Recommended IMAP Settings
- Incoming: `imap.northbridge.edu`, port 993 (SSL/TLS)
- Outgoing: `smtp.northbridge.edu`, port 465 (SSL) or 587 (STARTTLS)
- Authentication: SSO password or app password

## App Passwords
If MFA is enabled, generate an app password under **SSO > Security > App Passwords**.

## Common Issues
### AUTHENTICATIONFAILED
Usually an expired app password or recent SSO password change. Generate a new app password and re-add the account.

### Sync delayed by hours
1. Confirm device is online.
2. Remove and re-add the account profile.
3. Ensure Inbox/Sent/Drafts folders are subscribed.
4. If still delayed, open an Email ticket and attach client logs.

## Important
IT agents never ask students to share passwords in chat.
