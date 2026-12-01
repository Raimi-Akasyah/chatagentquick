# E-Tanya

A static front-end portal built with HTML, CSS, and vanilla JavaScript. The login and embed URL are provided by the portal's AWS Lambda Function URL.

## Open locally

Open `index.html` in a modern browser to go directly to the separate `login.html` page. After successful authentication, the browser navigates to the separate `chat.html` workspace.

The portal is static HTML, CSS, and vanilla JavaScript; no build step is required.

## Login and logout

The login form sends the portal's demo username and password to the configured AWS Lambda Function URL over HTTPS. The Lambda validates the demo login and returns the Quick Chat embed URL. The URL is held temporarily in `sessionStorage` during navigation, then consumed by `chat.html`; the password is not stored. Use the demo credentials configured for the Lambda; AWS or Quick credentials are not used in the portal.

Logout closes the embedded chat and returns the user to `login.html`. Reloading the chat page requires logging in again to obtain a fresh embed URL.

The portal domain must be whitelisted manually in the Amazon Quick allowed embedding domains.

## Quick Chat behaviour

The assistant workspace uses the official Amazon QuickSight Embedding SDK. On load, `initialPrompt` asks the agent to greet the user in Malay; `showInitialPromptMessage: false` hides that setup prompt from the conversation. The Pautan Pantas buttons send parliamentary-topic prompts directly into the embedded Quick chat.

The SDK version in use does not expose a method to start a new Quick Chat conversation in-place. Chat history controls are enabled in the embedded panel; Pertanyaan Baharu keeps the current login active and points the user to the panel's native new-chat control.

## Reka bentuk (log masuk + chat)

- Gaya visual mengikut mockup e-Tanya: navy, emas, biru lembut. Font Geist (Google Fonts).
- `img/parlimen-logo.svg` ialah pemegang tempat. Gantikan dengan logo rasmi Parlimen Malaysia (nama fail sama, atau tukar `src` dalam `login.html` dan `chat.html`).
- Latar log masuk menggunakan foto `parlimen-tower-clock-2560x1440.jpg.jpeg` pada kelegapan penuh dengan gradien biru lembut di langit.
- Chat Quick dipaparkan pada skala 90% dalam bingkai yang lebih luas supaya lebih banyak respons dapat dilihat.
- Menu sisi selain Pembantu AI dan Pautan Pantas belum ada halaman; klik memaparkan mesej "belum tersedia".
