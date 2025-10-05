# VPN Troubleshooting (WFH)

## Symptoms
- "Cannot connect"
- Auth succeeds but no internet
- Disconnects after 1–2 minutes

## Quick Fix
1. Restart the VPN client.
2. Switch to **home Wi-Fi** (avoid mobile hotspot).
3. Ensure **system time** is correct.
4. Re-import the **VPN profile** from the portal.

## Deeper Checks
- If Wi-Fi uses IPv6-only, disable IPv6 temporarily.
- Check firewall/AV not blocking `openvpn.exe` or `anyconnect`.
- For repeated drops, collect client logs and send to Service Desk.
