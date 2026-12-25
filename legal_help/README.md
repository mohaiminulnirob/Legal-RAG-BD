# AinPath | Bangladesh legal help

Double-click **Start-AinPath.cmd** in the project root on Windows. Leave the console open. Press Ctrl+C there to stop the local server. Alternatively, from the repository root run

```powershell
.\.venv\Scripts\python.exe -B -m legal_help
```

Open http://127.0.0.1:8765/ on the same computer. Use --port 8766 for a different port and open the corresponding URL. Local search needs no API key or Node installation.

## Case help

Open [Case help](http://127.0.0.1:8765/#case). Use the fictional example or supply 15–2,400 characters in English. Omit names, addresses, contact information, account numbers, confidential records and identifiers. Some patterns are blocked locally but there is no automatic anonymization. Consent is required for each submission. Use **Clear case** before leaving a shared device.

Set GROQ_API_KEY in the project root .env or server environment. A process environment value takes precedence. Never put credentials in browser code or commit the file. The configuration indicator only detects a value. Confirm the organization is on the Free plan before use. The app cannot inspect billing status. Calls consume the organization's quota.

After consent the server sends the description to Groq GPT-OSS 120B to suggest two English search phrases. It searches the local v2 index, then sends the description and bounded excerpts of up to six source sections for an explanation, a clarification question or an uncertainty response. No second call is made when no usable sources are found. The app never automatically retries. To clarify, edit the original scenario and resubmit with fresh consent.

Each explanation point needs a valid excerpt ID. The server supplies the Act, section, source link and verbatim text. These checks establish traceability only. They cannot detect every model error, unsuitable statute, omitted exception or incorrect interpretation. A malformed, incomplete or invalid response is withheld. If the provider fails, use local search or legal aid. The local app does not persist cases. Groq receives submitted text and its own data policies apply.

Search by English topic, Act name or a section such as "Penal Code section 302". Topic cards suggest narrower keywords. Check the source Act, geographic scope, exceptions and amendments. The [Bangladesh legal aid portal](https://nlaso.portal.gov.bd/) lists 16699. The phone button opens the device dialer. Public sites and calling require connectivity.

The v2 project BM25 index supplies up to ten keyword matches excluding records marked repealed. Results may be irrelevant, outdated, incomplete or mislabeled. The app's case assistant is separate from the frozen research pipelines. It provides provisional information only.

The app binds to loopback only and accepts POST queries without storing search history or logging requests. Only bookmark IDs persist in browser local storage. Other users of the same browser profile may see bookmarks. Do not expose this development server to the internet.

## Local requirements and checks

Use the project environment with rank-bm25 and NumPy and the trusted local data/processed/bm25_index_v2.pkl. The index is ignored by Git. Never load an untrusted pickle. On a separate installation missing this file, obtain the authorized v2 processed JSON and build a local copy only when the index is absent.

```powershell
$py = '.\.venv\Scripts\python.exe'
if (!(Test-Path data/processed/bm25_index_v2.pkl)) {
    & $py -B -m src.retrieval.bm25 build --input data/processed/legal_sections_v2.json --index data/processed/bm25_index_v2.pkl
}
& $py -B -m unittest legal_help.test_ui legal_help.test_case -v
```

These UI tests run independently of the research suites and use the installed index. All UI assets are served locally.
