# Company Assistant Portal

A static front-end proof of concept built with HTML, CSS, and vanilla JavaScript. No server, build step, external library, or backend is required.

## Open locally

1. Open the project folder containing `login.html`.
2. Open `login.html` in a modern web browser.
3. Sign in with the demo credentials below.

The portal uses browser `localStorage`, so it works when opened directly as local files in common modern browsers.

## Demo login

- **Email:** `demo@example.com`
- **Password:** `Demo1234!`

This is demo-only authentication. The signed-in email is stored as `loggedInUser` in `localStorage`; the password is not stored. The demo credentials are visible in the client-side JavaScript. This is not secure authentication and must not be used in production.

## Add the Amazon Quick chat embed

In `chat.html`, locate the marked placeholder inside the chat container:

```html
<!-- PASTE AMAZON QUICK CHAT AGENT EMBED CODE HERE -->
```

The iframe in `chat.html` uses the Amazon Quick embed snippet provided for AI Pintar Sidang. A direct link is also available below the frame as a fallback. The portal URL must be whitelisted manually in Amazon Quick.

If you receive updated embed code, replace the iframe inside the marked placeholder area.
