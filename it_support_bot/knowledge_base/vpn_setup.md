# VPN Setup

## Windows VPN setup

1. Open the Company VPN client from the Start menu.
2. Enter the VPN server name: vpn.example.com.
3. Select the correct connection profile, usually "Office VPN" or "Remote Access".
4. When prompted, sign in with your work account and MFA.
5. If the device is not enrolled, install the company VPN profile from the software catalog first.
6. Confirm that the VPN status changes to "Connected".

## macOS VPN setup

1. Open System Settings > Network.
2. Click the "+" button and choose VPN.
3. Set the VPN type to IKEv2 or AnyConnect depending on the approved client.
4. Enter the server address `vpn.example.com`.
5. Save the profile and select it from the VPN menu in the top bar.
6. Authenticate with your work account and MFA.

## Troubleshooting

- If the VPN fails to connect, confirm the client is up to date.
- Disable and re-enable the VPN adapter if the connection is stalled.
- Check whether the user is on the company network or remote from a trusted device.
- If the issue persists for more than 15 minutes, escalate to the network team.
