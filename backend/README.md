# Backend

`app.py` is the initial Flask server and health check.

Next implementation stage:
1. Verify Supabase Auth access tokens on every resident request.
2. Add an authenticated endpoint to create visitor passes.
3. Generate a cryptographically random QR token and store only its SHA-256 hash.
4. Add an endpoint for residents to revoke their own passes.
5. Add a scanner verification endpoint that calls the `consume_visitor_pass` SQL function.
6. Return a simple allow/deny response to the local scanner.

Do not deploy with Flask debug mode enabled. Do not expose the Supabase service-role key to the browser.
