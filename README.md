# Company Assistant Portal

A static front-end portal built with HTML, CSS, and vanilla JavaScript. The login and embed URL are provided by the portal's AWS Lambda Function URL.

## Open locally

Open `index.html` in a modern browser. It redirects to `chat.html`, where the portal has one login flow and one logout button. `login.html` also redirects to the same page.

The portal is static HTML, CSS, and vanilla JavaScript; no build step is required.

## Login and logout

The login form sends the portal's demo username and password to the configured AWS Lambda Function URL over HTTPS. The Lambda validates the demo login and returns the Quick chat embed URL. Use the demo credentials configured for the Lambda; AWS or Quick credentials are not used in the portal.

Logout closes the iframe and clears the password field. The Quick session itself remains active until its configured expiry; a new login requests a new embed URL.

The portal domain must be whitelisted manually in the Amazon Quick allowed embedding domains.
