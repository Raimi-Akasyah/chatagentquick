# E-Tanya

A static front-end portal built with HTML, CSS, and vanilla JavaScript. The login and embed URL are provided by the portal's AWS Lambda Function URL.

## Open locally

Open `index.html` in a modern browser to go directly to the separate `login.html` page. After successful authentication, the browser navigates to the separate `chat.html` workspace.

The portal is static HTML, CSS, and vanilla JavaScript; no build step is required.

## Login and logout

The login form sends the portal's demo username and password to the configured AWS Lambda Function URL over HTTPS. The Lambda validates the demo login and returns the Quick Chat embed URL. The URL is held temporarily in `sessionStorage` during navigation, then consumed by `chat.html`; the password is not stored. Use the demo credentials configured for the Lambda; AWS or Quick credentials are not used in the portal.

Logout closes the embedded chat and returns the user to `login.html`. Reloading the chat page requires logging in again to obtain a fresh embed URL.

The portal domain must be whitelisted manually in the Amazon Quick allowed embedding domains.

## Pautan Parlimen dan semakan AI

- Halaman log masuk menyediakan pautan terus ke senarai Ahli Dewan Rakyat, Ahli Dewan Negara dan takwim rasmi Parlimen. Makluman “Persidangan seterusnya: Khamis” ialah nota yang perlu disahkan dan dikemas kini berdasarkan takwim rasmi; ia bukan tarikh dinamik.
- Ruang chat memaparkan peringatan bahawa kandungan AI ialah draf bantuan dan pengguna perlu menyemak fakta, sumber serta pematuhan sebelum digunakan. Teks ini ialah panduan penggunaan, bukan nasihat undang-undang atau pengganti semakan rasmi.

## Quick Chat behaviour

The assistant workspace uses the official Amazon QuickSight Embedding SDK. On load, `initialPrompt` asks the agent to greet the user briefly in Malay; `showInitialPromptMessage: false` hides that setup prompt from the conversation. The workspace and chat column use a white background to blend with the embedded chat. The embedded Quick Chat composer is enabled with file attachments and web search (`allowFileAttachments` and `showWebSearch`); the SDK requests Quick's native web-search button, but its display depends on Quick account and agent permissions. The fixed agent ID locks the session to the e-Tanya agent, and `showAgentKnowledgeBoundary: false` hides the knowledge-boundary selector only; it does not select or enforce a specific Space. `footerOptions` hides the Amazon branding and usage-policy footer. Typed messages and attachments are handled inside Amazon Quick and are not exposed to the portal. The portal shows five initial parliamentary task prompts, then five client-side follow-up suggestions based on the latest prompt sent via `sendPrompt`. Quick Chat does not expose a typed-message callback or APIs to style or resize its internal prompt area, agent label, or composer background, so messages typed directly into its composer do not update the suggestion context. The portal's status messages are visually hidden but remain available to assistive technology. Query history is kept in `sessionStorage` for the current browser session and cleared on logout.

### Gelung maklum balas untuk memperbaik prompt

Matlamatnya ialah mempelajari jenis arahan yang menghasilkan draf soalan lebih berguna, kemudian mengemas kini templat prompt berdasarkan pola itu. Ini bukan latihan automatik model.

Aliran yang disyorkan:

1. Selepas menyemak hasil, pengguna secara sukarela menilai sama ada draf boleh digunakan atau perlu dibaiki, dan memilih sebab ringkas seperti fakta tidak cukup, soalan terlalu umum, kementerian tidak tepat atau format perlu diubah.
2. Sistem memadankan penilaian itu kepada kategori dan versi templat prompt. Untuk prompt yang ditaip terus dalam Quick Chat, pengguna perlu memilih kategori secara manual kerana SDK tidak memberitahu portal prompt yang dihantar.
3. API yang disahkan menyimpan kategori/versi templat, penilaian dan sebab berstruktur sahaja. Jangan simpan teks prompt, jawapan atau dokumen dalam log maklum balas. Hadkan akses, tempoh simpanan dan paparan kepada data agregat.
4. Pentadbir meneliti pola agregat, mengemas kini templat, kemudian menguji versi baharu dengan set soalan penilaian sebelum diterbitkan.

SDK embedding semasa tidak mendedahkan jawapan AI, status selesai bagi setiap jawapan, atau teks yang ditaip dalam composer Quick. Jadi portal belum boleh mengaitkan hasil dengan prompt secara automatik, dan belum mempunyai backend untuk pembelajaran merentas pengguna. Langkah pertama yang boleh dilaksanakan sekarang ialah borang penilaian manual yang jelas; penyimpanan dan analisis bersama memerlukan endpoint backend yang disahkan serta kelulusan privasi. Sehingga itu, jangan dakwa bahawa prompt sedang belajar atau bertambah baik secara automatik.

## Draft Saya

Draft Saya is a manual editor. Users copy a response from the embedded Quick Chat, paste it into the editor, and can save, edit, copy, delete, or download it as a `.txt` file. The embedding SDK does not expose Quick Chat responses to the portal, so drafts are not captured automatically. Drafts are stored in browser `localStorage`, scoped to the logged-in username on that browser and device; they are not synced to other devices or cleared on logout.

Chat history controls are enabled in the embedded panel. Start a new conversation with the panel's native **New Conversation** control; the portal does not provide a separate button because the SDK version in use has no public in-place new-conversation method.

The browser receives the Quick Chat embed URL from the login Lambda. The embedding SDK sets `agentOptions.fixedAgentId` to `c3e2e48f-6e3b-4847-bf48-615420527585` so the chat is locked to the new e-Tanya agent. The Lambda-generated embed URL and Quick account must have permission to access this agent; if not, Quick Chat may fail to load. Verify the agent ID and embedding permissions in Quick administration. The visible `UNKNOWN` assistant label is not an agent identity.

## Radar Isu and Mod Dewan (demo templates)

Both views are front-end templates filled with **made-up sample data**. Every screen labels the data as sample data.

- **Radar Isu** (`js/radar-isu.js`, data in `data/radar-isu.json`) plots rising issues by momentum score and sector. It filters by "Kawasan saya", "Dalam Dewan hari ini" or "Dari perbualan", and shows each issue's trend, sentiment, sources and link to Parliament. Buttons send the issue context to the Quick agent through `sendPrompt`, or save a summary to Draf Saya. A Radar card in the chat's right-hand panel shows the hottest issues. When a prompt sent through the portal matches an issue's keywords, it shows that issue instead.
- **Mod Dewan** (`js/mod-dewan.js`, data in `data/mod-dewan.json`) simulates the supplementary-question moment:
  - order-paper countdown;
  - the Minister's answer, played line by line;
  - gap detection, a fact check and the answer-tree match;
  - a 30-second timer and three ready-made questions;
  - teleprompter, one-tap edits and a rules check (one question, related, not a speech);
  - Plan B and a researcher note.
  
  The result can be saved to Draf Saya or sent to the Quick agent for review.
- **Production path:** keep the JSON shape and replace each `DATA_URL` with an API endpoint (for example API Gateway + Lambda in front of a scheduled ingestion pipeline and Amazon Bedrock). The "Cara Radar Isu dibina" section in the Radar view lists the intended pipeline.
- **Limit:** "Dari perbualan" only sees prompts sent through the portal's buttons. Text typed directly into the Quick composer is not exposed by the embedding SDK.

## Reka bentuk (log masuk + chat)

- Gaya visual mengikut mockup e-Tanya: navy, emas, biru lembut. Portal menggunakan system font stack yang sama seperti Bootstrap pada laman rasmi Parlimen Malaysia. Font di dalam iframe Amazon Quick dikawal oleh Quick.
- `Coat_of_arms_of_Malaysia.svg` ialah jata negara, manakala `Parliament_Of_Malaysia.svg.webp` ialah logo Parlimen. Kedua-duanya digunakan dalam lockup halaman log masuk dan chat.
- Latar log masuk menggunakan foto `parlimen-tower-clock-2560x1440.jpg.jpeg` pada kelegapan penuh dengan gradien biru lembut di langit.
- Chat Quick menggunakan keseluruhan bingkai yang lebih tinggi, tanpa penskalaan iframe, supaya respons lebih mudah dibaca.
- Menu sisi menyediakan Pembantu AI e-Tanya, Radar Isu (demo), Mod Dewan (demo), Draf Saya dan Panduan Pengguna. Panel kanan chat menyediakan prompt khusus urusan Parlimen yang terus dihantar kepada agent, serta kad Radar Isu.
