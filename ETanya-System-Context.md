# Konteks Sistem e-Tanya

Dokumen ini merangkum tujuan, seni bina, ciri, keputusan reka bentuk, batasan teknikal dan perkara yang masih perlu disahkan untuk sistem e-Tanya. Ia disediakan sebagai konteks untuk kerja pembangunan seterusnya.

**Tarikh dikemas kini:** 2 Disember 2026  
**Repositori:** `Raimi-Akasyah/chatagentquick`  
**Branch deployment:** `main`  
**Versi terkini yang telah dipush:** `58b867f` — `Add manual drafts and parliamentary prompts`

> Kata laluan, nilai rahsia Lambda, dan URL endpoint autentikasi tidak disalin ke dalam dokumen ini.

## 1. Tujuan produk

e-Tanya ialah portal demo untuk membantu Ahli Parlimen dan penyelidik menyediakan pertanyaan serta bahan urusan Parlimen. Portal menggunakan Amazon Quick sebagai AI chat agent dan antara muka portal menggunakan Bahasa Melayu dengan gaya visual berasaskan Parlimen Malaysia.

Keutamaan produk yang telah dinyatakan:

- Pastikan pengalaman bermula dengan login dan selepas itu terus ke Pembantu AI e-Tanya.
- Kekalkan Amazon Quick sebagai AI chat yang digunakan.
- Jangan cadangkan Quick Flows, Quick Automate atau dashboard sebagai ciri yang diminta.
- Gunakan istilah serta prompt yang sesuai untuk pertanyaan, ucapan dan urusan Parlimen.
- Jangan mendakwa portal boleh membaca jawapan agent jika SDK tidak menyediakan keupayaan itu.

## 2. Seni bina semasa

```text
Pengguna
  |
  v
GitHub Pages: index.html -> login.html
  |
  | POST username/password melalui HTTPS
  v
AWS Lambda Function URL
  | semak env vars demo
  | generate registered-user embed URL untuk Quick Chat
  v
login.html menyimpan URL sementara dalam sessionStorage
  |
  v
chat.html -> Amazon Quick Chat dalam cross-origin iframe
```

### Komponen

| Komponen | Tanggungjawab |
|---|---|
| `index.html` | Mengalihkan pengguna ke halaman login. |
| `login.html` | Borang login, tunjuk/sembunyi kata laluan dan permintaan kepada Lambda. Selepas berjaya, simpan embed URL serta nama pengguna sementara dalam `sessionStorage` dan buka `chat.html`. |
| AWS Lambda | Kod berada di luar repositori. Mengesahkan akaun demo dan memanggil Amazon Quick API untuk mendapatkan URL embed. |
| `chat.html` | Ruang kerja, navigasi, prompt Parlimen, Draf Saya dan Quick Chat embed. |
| `css/style.css` | Gaya login, header, ruang kerja dan paparan responsif. |
| GitHub Pages | Menghidangkan laman statik daripada `main`. Tiada proses build front-end diperlukan. |

Lambda yang diterangkan pengguna menggunakan `boto3` di `ap-southeast-2`, operasi `generate_embed_url_for_registered_user`, pengalaman `QuickChat`, tempoh sesi tiga jam dan senarai domain dibenarkan. Nama env vars yang berkaitan ialah `DEMO_USERNAME`, `DEMO_PASSWORD`, `AWS_ACCOUNT_ID`, `QUICK_USER_ARN` dan `ALLOWED_DOMAIN`; nilainya tidak disimpan dalam dokumen ini.

### Aliran login

1. `index.html` mengalihkan ke `login.html`.
2. `login.html` menghantar nama pengguna dan kata laluan kepada Lambda.
3. Lambda mengembalikan URL embed Quick Chat selepas login diterima.
4. URL embed dan nama pengguna dimasukkan ke `sessionStorage`; kata laluan tidak disimpan.
5. `chat.html` menggunakan URL itu untuk memanggil SDK embed dan kemudian membuang nilai URL daripada `sessionStorage`.
6. Jika `chat.html` dibuka tanpa URL embed, pengguna dialihkan semula ke login.
7. Login semula diperlukan selepas reload kerana URL embed digunakan sekali dalam aliran halaman.

Login ini dibina untuk demo dengan satu akaun melalui env vars Lambda. Ia bukan sistem akaun berbilang pengguna yang lengkap. Jangan masukkan kata laluan, token, nilai ARN atau maklumat rahsia ke fail dokumentasi, log awam atau Git.

## 3. Antara muka semasa

### Halaman login

- Halaman berasingan daripada chat.
- Foto bangunan Parlimen dengan warna biru/navy, teks putih dan kad login di tengah.
- Menggunakan jata negara dan logo Parlimen yang dibekalkan dalam repositori.
- Ada kawalan tunjuk/sembunyi kata laluan.
- Pautan “Lupa Kata Laluan?” memberi arahan untuk menghubungi pentadbir; ia bukan reset automatik.

### Ruang kerja chat

- White background supaya ruang Quick Chat nampak sebati dengan halaman.
- Header Parlimen/e-Tanya, navigasi sebelah kiri, ruang chat utama dan panel prompt di sebelah kanan.
- Navigasi: **Pembantu AI e-Tanya**, **Draf Saya**, **Panduan Pengguna**.
- Chat Quick berada di dalam iframe cross-origin yang dijana oleh SDK. Portal tidak mengawal markup dalam iframe.

### Prompt urusan Parlimen

Apabila tiada prompt portal terdahulu, panel menunjukkan lima prompt utama:

1. Soalan lisan
2. Soalan bertulis
3. Ucapan atau perbahasan
4. Nota taklimat isu
5. Soalan susulan Menteri

Menekan prompt menghantarnya terus kepada agent menggunakan `QuickChatExperience.sendPrompt()`. Selepas prompt portal berjaya dihantar, panel memaparkan lima cadangan susulan berdasarkan teks prompt terakhir yang dihantar melalui panel. Konteks prompt disimpan sementara dalam `sessionStorage` untuk sesi browser.

**Batasan:** SDK tidak memberikan callback untuk membaca teks yang pengguna taip terus di dalam composer Quick Chat. Oleh itu, prompt yang ditaip sendiri di dalam iframe tidak mengemas kini cadangan susulan portal. Portal juga tidak menjana cadangan daripada jawapan agent.

### Draf Saya

Draf Saya ialah alat manual portal, bukan ciri Quick:

- Pengguna salin jawapan daripada Quick Chat dan tampal ke editor.
- Boleh buat draf, simpan, buka, edit, padam, salin kandungan dan muat turun sebagai `.txt`.
- Data disimpan dalam `localStorage` browser, dengan kunci berasaskan nama pengguna.
- Draf kekal selepas logout pada browser/peranti yang sama; ia tidak disegerakkan ke peranti lain dan tiada backend untuk penyimpanan awan.
- Kandungan tidak diambil secara automatik daripada iframe Quick Chat.
- Editor memberi amaran untuk perubahan yang belum disimpan apabila pengguna cuba meninggalkan halaman atau logout.

Jangan anggap `localStorage` sebagai storan sesuai untuk dokumen sulit atau peranti kongsi.

## 4. Integrasi Amazon Quick

Repositori menggunakan `amazon-quicksight-embedding-sdk@2.12.1`. Konfigurasi semasa di `chat.html`:

- `agentOptions.fixedAgentId`: `c3e2e48f-6e3b-4847-bf48-615420527585`
- `allowFileAttachments: true`
- `showWebSearch: true`
- `showAgentKnowledgeBoundary: false`
- `showChatHistory: true`
- `showPromptArea: true`
- `initialPrompt`: minta agent menyapa YB secara ringkas dalam Bahasa Melayu
- `showInitialPromptMessage: false`
- Footer branding dan usage policy disembunyikan melalui `footerOptions`

### Batasan SDK/iframe yang penting

- `fixedAgentId` memilih agent; ia tidak memilih atau mengunci Space.
- `showAgentKnowledgeBoundary: false` hanya menyembunyikan pemilih knowledge boundary. Ia **tidak** membuktikan agent sedang menggunakan Space tertentu.
- `sendPrompt()` membolehkan portal menghantar prompt programatik, tetapi SDK tidak menyediakan API awam untuk membaca jawapan agent atau kandungan perbualan.
- Quick Chat composer berada dalam cross-origin iframe. CSS portal tidak boleh dipercayai untuk mengubah saiz composer, label agent, menu dalaman atau warna latar iframe.
- SDK tidak menyediakan callback untuk melihat teks yang ditaip pengguna dalam composer Quick.
- SDK semasa tidak mendedahkan kaedah awam untuk portal menghidupkan upload atau web search daripada composer tersuai. Sebab itu portal mengekalkan composer native Quick Chat.
- Butang chat history dikendalikan oleh Quick di dalam panel.

### Perkara Quick yang tidak sesuai atau tidak disahkan untuk e-Tanya

- **Q Topic / Generative Q&A:** API embed disokong secara teknikal, tetapi Q Topic memerlukan dataset berstruktur dengan metadata/fields dan tetapan akses. Sumber Parlimen e-Tanya yang dibincangkan ialah dokumen/teks kualitatif, jadi Q Topic bukan pilihan praktikal untuk sistem semasa.
- **Apps in Quick:** Produk Apps wujud, tetapi SDK embedding yang digunakan portal tidak mempunyai kaedah awam `embedQuickApp`. Jangan janji ia boleh diletakkan dalam iframe e-Tanya.
- **Draft Saya automatik:** Tidak boleh membaca respons Quick Chat melalui API SDK semasa. Jika Draft Saya diperlukan, gunakan aliran manual portal atau reka bentuk integrasi lain yang disokong dan disahkan.
- **Quick Flows, Quick Automate dan dashboard:** Bukan skop yang diminta pengguna.

## 5. Isu dan perkara yang belum disahkan

### Web Search tidak kelihatan

Kod meminta `showWebSearch: true`, dan embed URL yang pernah diperiksa mengandungi parameter Web Search. Walau begitu, menu composer yang dilihat pengguna hanya memaparkan File upload. Punca sebenar belum dibuktikan. Jangan menyatakan ia pasti disebabkan agent, permission atau perubahan code tanpa ujian. Periksa konfigurasi dan kelayakan Quick/agent secara berasingan.

### Space/knowledge boundary

Pemilih knowledge boundary kini disembunyikan. Ini tidak mengunci Space “AI Pintar Ahli Parlimen”. Jika sistem mesti menggunakan Space tertentu, sahkan konfigurasi agent di Quick dahulu; jangan anggap keadaan tersembunyi bermakna Space itu telah dipilih.

### Logout SDK

Kod logout cuba memanggil `quickChatExperience.close()` dalam `try/catch`. Pernah diperhatikan ralat browser bahawa `close` bukan fungsi; ralat itu dilog dan navigasi logout masih diteruskan. Semak API SDK semasa sebelum mengubah bahagian ini.

### Sempadan data

- Lambda dan konfigurasi AWS sebenar tidak berada dalam repositori.
- Integrasi live memerlukan embed URL, permission Quick, domain dibenarkan dan konfigurasi agent yang betul.
- Ujian front-end sahaja tidak membuktikan operasi agent atau Lambda secara live.

## 6. Sejarah perubahan penting

- Login dan chat dipisahkan menjadi halaman berasingan.
- Login dipusatkan dan kontrasnya diperbaiki mengikut gaya Parlimen.
- Logo jata negara dan logo Parlimen digunakan pada header.
- Quick Chat di-embed menggunakan SDK rasmi; portal tidak lagi cuba membina composer sendiri supaya fungsi native seperti attachment kekal.
- Prompt cadangan dihantar melalui `sendPrompt`; cadangan susulan portal bergantung pada prompt portal terakhir.
- Quick Chat dikemas kini dengan agent e-Tanya baharu.
- Panel chat luar dijadikan putih dan tanpa border/shadow yang menonjol.
- Draf manual dan prompt khusus urusan Parlimen ditambah dalam commit `58b867f`.

## 7. Fail penting

- [`index.html`](./index.html) — pintu masuk yang mengalihkan ke login.
- [`login.html`](./login.html) — borang login dan panggilan Lambda.
- [`chat.html`](./chat.html) — embed Quick Chat, prompt Parlimen, navigasi dan Draf Saya.
- [`css/style.css`](./css/style.css) — gaya dan responsif.
- [`README.md`](./README.md) — nota ringkas projek.
- [`Coat_of_arms_of_Malaysia.svg`](./Coat_of_arms_of_Malaysia.svg) — jata Malaysia.
- [`Parliament_Of_Malaysia.svg.webp`](./Parliament_Of_Malaysia.svg.webp) — logo Parlimen.
- `parlimen-tower-clock-2560x1440.jpg.jpeg` — imej latar login.

## 8. Pembangunan dan penerbitan

- Projek static HTML/CSS/JavaScript; tiada build step.
- Semak perubahan menggunakan `git diff --check` dan parse skrip inline JavaScript dengan Node.
- Ujian smoke pernah digunakan untuk navigasi, prompt, dan operasi CRUD/copy/download Draf Saya.
- Push ke `main` mencetuskan GitHub Pages deployment. Pengesahan deployment terakhir bagi ciri Draf Saya berjaya.
- Sebelum perubahan seterusnya, semak `git status` dan diff supaya kerja pengguna lain tidak tertindih.
- Jangan commit credential, nilai rahsia Lambda atau maklumat peribadi.

## 9. Rujukan awam

- Portal live: <https://raimi-akasyah.github.io/chatagentquick/chat.html>
- Repositori: <https://github.com/Raimi-Akasyah/chatagentquick>
- Amazon Quick overview: <https://docs.aws.amazon.com/quick/latest/userguide/what-is.html>
- Quick Topics: <https://docs.aws.amazon.com/quick/latest/userguide/topics-create.html>
- Generative Q&A embedding: <https://docs.aws.amazon.com/quick/latest/userguide/embedding-gen-bi.html>
- QuickSight Embedding SDK types (2.12.1): <https://unpkg.com/amazon-quicksight-embedding-sdk@2.12.1/dist/index.d.ts>
