# E-Tanya

A static front-end portal built with HTML, CSS, and vanilla JavaScript. The login and embed URL are provided by the portal's AWS Lambda Function URL.

## Open locally

Open `index.html` in a modern browser for the E-Tanya landing page. Select **Log masuk ke AI Pintar Ahli Parlimen** to open the separate `login.html` page. After successful authentication, the browser navigates to the separate `chat.html` workspace.

The portal is static HTML, CSS, and vanilla JavaScript; no build step is required.

## Login and logout

The login form sends the portal's demo username and password to the configured AWS Lambda Function URL over HTTPS. The Lambda validates the demo login and returns the Quick Chat embed URL. The URL is held temporarily in `sessionStorage` during navigation, then consumed by `chat.html`; the password is not stored. Use the demo credentials configured for the Lambda; AWS or Quick credentials are not used in the portal.

Logout closes the embedded chat and returns the user to `login.html`. Reloading the chat page requires logging in again to obtain a fresh embed URL.

The portal domain must be whitelisted manually in the Amazon Quick allowed embedding domains.

## Parliamentary prompt suggestions

The assistant workspace includes Malay prompt suggestions aligned with parliamentary questions. It uses the official Amazon QuickSight Embedding SDK; selecting a suggestion sends it directly into the embedded Quick chat. The Lambda must return a Quick Chat embedding URL supported by the SDK.
