# Entrance scanner

This folder will contain the local Python program running on the security
laptop. It will:
1. Read a QR code using the laptop webcam.
2. Send the opaque token to the Flask verification endpoint.
3. Receive an allow/deny result.
4. Send a serial command to Arduino only when the backend approves the pass.

The scanner must fail closed: if the backend is unreachable or the response is
unclear, it must not send the gate-open command.
