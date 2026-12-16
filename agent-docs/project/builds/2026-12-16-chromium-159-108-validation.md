# Chromium 159.0.8154.108 development adoption

The [input review](2026-12-15-chromium-159-108.md) records the exact PR bases, dependency order and archive reconstruction. On December 16, wukko approved [Helium #3213](https://github.com/imputnet/helium/pull/3213). The merged commit `e5c0cba4e67c1442db70ade231531004bbe872b9` and the reviewed head share tree `b37689ba37f650ecf666ce774fb1f6378f65471c`. [Ungoogled #4095](https://github.com/ungoogled-software/ungoogled-chromium/pull/4095) remained open at `bbad106a0920bbc2861c3196b60f7442200e85d9`. The [Linux build comment](https://github.com/ungoogled-software/ungoogled-chromium/pull/4095#issuecomment-7764594092) included [#4091](https://github.com/ungoogled-software/ungoogled-chromium/pull/4091) for a non-LTO linker issue. Both Lune builds used ThinLTO and linked without it.

## Inputs and preparation

- Local input refs under `inputs/chromium-159-108-pr1/` select Core `df651d7cea4f0d2254ea8e04c30a9bd41314855d` and platform `bf20ec38b86232254875c0fc04d4ac89664de156`. Core merge `525ab77f7b30b0c81e61abc19b4e58d3f4759be8` incorporates the ungoogled PR. The platform gitlink pins the attributed Helium refresh.
- The browser lock SHA-256 is `cdaa8620537ae730062fe95125d6422dbebfcbbf2f46d466b330a76c3ff265c0`. Both host archive preparations replayed 431 Core and 467 platform patches with zero fuzz. All 2,529 compared source and onboarding paths matched. The parity report SHA-256 is `10171ffb30d624f1e02e4a91294453de32d9783f181f4f06b64ab9957cdcbf48`.
- Host tools differ by architecture. Apple Silicon tools matched the recipe. Intel host tools matched the prior Intel toolchain. Both PGO inputs matched across overlays. Both target builds used the arm64 host preparation and the updated recipe. The complete post-build inventory matched all 573,112 files and 130 symlinks. Prepared report SHA-256 is `920624c67bc235895c9fdee9cec979a7a5cac295bd51978e5490429a5cc2f4ee`.

| Target and runtime | Build | Lune Framework SHA-256 |
| --- | --- | --- |
| arm64 native | 2h 04m | `ae5cb585ddbabe21e834f5e53ceb570fd1bd394ca377a34b72ddd0c745d45d26` |
| x86_64 under Rosetta | 3h 00m | `d36d65a2504a0a0cab9955124669a7083fc4bb80d202dc5c9e141ef05cbea65c` |

## Checks on both targets

- Smoke passed with matching .108 ChromeDriver, internal artwork, UI, settings and write/read phases. Driver metadata retains the .107 archive revision. Tooling ran 110 tests with one skip on the isolated port branch. Both targets passed focused sidebar globe, media toolbar, fullscreen hover, toolbar symbols, pinned drag and native focus tests.
- [Profile upgrade](../../../scripts/check-chromium-profile.py) reopened an isolated 26.1215.2 profile with persistent local account cookie, localStorage, Cache Storage and active service worker, then discarded and reloaded the tab. [Media](../../../scripts/check-chromium-media.py) transferred video PiP between tabs, closed the original owner and checked continued playback. Canvas, WebGL2, WebGPU command submission and PDF viewer startup passed.
- The native menu moved two nonadjacent tabs selected in reverse order into another window's group, preserving tabstrip order and leaving the intervening tab behind. Shared pinned groups and splits survived upgrades and restarts. One cross-architecture fixture run failed its two-window check in .59 before launching .108. The unchanged cross-architecture repeat and both same-architecture runs passed. Older Tabs recovery distinguished a whole-window restore from reopening an individual tab. Default and saved New Tab startup choices passed.
- The tab API retained the favicon through ten samples of a delayed same-origin navigation and cleared it on an iconless page. This checks state, not frame-by-frame paint. The ordinary download matched the fixture bytes. The upstream incognito warning is Android-only. On macOS the Save sheet stayed up after closing the initiating private tab on both .59 and .108. Cancelling it left the other tab responsive.
- Fullscreen dismissed an open popover and restored page focus on exit. JavaScript confirmation and HTTP sign-in sheets opened and cancelled. The sign-in sheet exposed a secure field. Pinned extension popups stayed in the work area with the button visible at the middle, bottom and left screen positions. The probe used the actual button frame because the toolbar shares the browser window.

Local logs are under `.work/chromium-159-108/`. These development checks cover fixture data and the tested browsers. They do not establish native Intel operation, live account authentication, visual absence of flicker, signed application updates or release acceptance.
