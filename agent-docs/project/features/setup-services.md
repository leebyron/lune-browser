# Setup Services and one-time password manager installation

## Helium 0.23.4.1 on Chromium 159

Setup lists **Detect Wi-Fi sign-in pages** and **Support website push notifications** above security component updates. Both start on. Setup confirmation records whether all six Helium services were selected. Use Defaults also records all on. Any service left off at confirmation makes future additions start off. Later Settings edits do not change that decision. Consent and site notification permissions remain separate.

Profiles from before this marker have no historical Setup snapshot. On upgrade, infer all on only from completed onboarding, recorded consent, an enabled master switch and all four old Mac services enabled. Preserve saved individual values. Future additions need a schema version and preference entry in the profile migration, plus coverage in the Setup service list and tests.

[Paired adoption evidence](../builds/2026-12-27-helium-0234-adoption.json) records the tested inputs and limits.

### Regression checks

Run `scripts/check-setup-services.py OUTPUT_DIR EVIDENCE_DIR --only cname` against the staged app and matching ChromeDriver. Use a fresh evidence directory. The disposable profile uses a loopback DNS-over-HTTPS fixture with a temporary certificate. The ordinary script must load in every case. The metrics script must load with uBlock off or without an alias. With uBlock enabled and the tracker alias present, the fixture must see the DNS request and no HTTP request for the metrics script. The test runs as part of the default service suite. Both source preparation paths also check the bundled extension's DNS arguments against the browser API.

Use `--only configuration` for service inheritance and actual page preloading. Use `--only upgrade --previous-output PREVIOUS_DIR` to exercise prior profiles and repeated Setup navigation. The browser smoke suite checks the visible names and row order. The custom push server remains available in Settings. Site permission and a subscription are still required for push.

## Previous behavior and validation

The November 27, 2026 revision selects the one-line provider disclosure, updated toggle copy, and shorter password manager notice for future builds through `inputs/setup-services-copy-6/macos`.

Status: accepted November 14, 2026 and selected for future main builds through `inputs/setup-services-1/macos` at `956bc5a32fbdc7cdf89ee1ba5946683a6f69d71f`. Published 26.1114.1 remains unchanged. Privacy policy work remains deferred.

## Behavior

The current review preview adds Privacy to the sequence after Search engine and before Services. Services introduces the section with “Control Lune’s connections beyond the websites you visit.” Automatic browser updates and search suggestions are the first two controls. They remain independent of Helium. Toggle titles say what they enable and descriptions explain how the feature works. The security component updates option appears last and describes certificate protections.

Privacy offers Block ads and trackers, Remove tracking parameters, Fingerprinting protection, Opt out of websites sharing your information (Global Privacy Control), and Do Not Track. The blocker and link cleanup descriptions identify the pre-bundled lists. The Global Privacy Control description reads “Send a Global Privacy Control signal to limit the sale or sharing of your data.” Global Privacy Control and Do Not Track default to on, and Use Defaults enables both. Confirming Privacy with the blocker on authorizes its local installation. Going Back or skipping Privacy leaves a fresh profile without installation authorization. Confirmed changes to existing blockers use the extension registrar and respect policy. The blocker option is independent of Helium services.

Services omits the custom-instance row. Automatic browser updates and search suggestions appear above the separator. The toggle controls retain their compact layout and 12px separator margins. Any part of a switch row in Setup activates the switch. The switch also supports keyboard focus and Space.

Below the separator, one centered disclosure uses the welcome footer’s privacy typography. “Helium Services” links to the [Helium Services project](https://github.com/imputnet/helium-services) and “does not collect” links to [Helium’s privacy policy](https://helium.computer/privacy). Both links open in separate tabs.

Setup omits the Helium master switch. The visible Helium choices determine its value, including setting it off when every applicable service is off. A profile with a previously disabled master displays its remembered service choices as off; choosing one service does not reactivate the others. Settings retains its existing master switch. Next confirms service consent and the suggested-search recommendation. Use Defaults and unchanged custom setup produce the same service preferences.

Update privacy filter lists through Helium controls downloads by uBlock Origin and the list Lune downloads for native link cleanup. Lune can refresh its rules with uBlock Origin disabled. With updates off, native cleanup uses the packaged rules. Settings → Privacy and security → Remove tracking parameters controls local cleanup and domain exclusions. [Tracking parameters in opened and copied links](tracking-query-cleanup.md)

The Password manager subtitle reads “Install a password manager as a browser extension.” The step and its progress dot remain available when extension services are off. The notice title is “Extensions are disabled” and its description is “Allows a one-time download through Helium's proxy. Updates remain disabled.” Merely opening the page sends no extension-service request. The centered warning fits its contents up to 640 px and wraps in narrower windows. Its text is left-aligned, with a vertically centered warning triangle on its left.

The native onboarding handler restricts requests to the six offered password manager IDs and requires an explicit installation-only permission argument when ordinary service access is unavailable. The permission is carried by the selected installer through metadata and package downloads, including required modules. It is not a global preference override: unrelated extension installs, background extension updates, other Helium services, and saved consent/settings retain their existing gates. The normal native extension permission prompt and package verification remain in place.

Setup registers a standard browser leave warning while `completed_onboarding` is false. Completing setup or choosing Use Defaults clears that condition before navigation. The browser controls the wording and requires a prior user interaction before displaying a `beforeunload` prompt.

## Validation and reproducible checks

The paired adoption builds passed complete zero-fuzz preparation and source parity, packaged browsing and Settings smoke, and the Setup flow with the updated password-manager warning. The Intel checks ran under Rosetta. [Adoption evidence](../builds/2026-11-27-setup-services-copy.json)

The Services disclosure revision was checked at desktop and narrow widths in light and dark, with keyboard activation of both links. A separate test of installed Lune 26.1125.1 (Chromium 159.0.8154.34, arm64) opted in only to component updates in a disposable profile. CRLSet installed version `10940` through Helium’s component update endpoint. Widevine returned “Update error,” remained at `0.0.0.0`, and no CDM was installed. A secure-context Widevine request with H.264 and AAC was rejected before and after the update attempt. The setup description names certificate protections. The test used no Netflix account. [Widevine investigation #57](https://github.com/leebyron/lune-browser/issues/57)

The existing `.work/older-tabs-arrangement` prepared source and incremental outputs are reused above adopted platform input `0acd40ed5d8f40d7dfe2445cff7ca5578b510a05`. No additional Chromium source copy was created. Reusable service behavior, Lune provider copy and the close warning are separate patches. Strict focused replay of all 26 affected files has zero fuzz, zero offsets and exact source parity; this is not a new full Chromium preparation.

`scripts/check-setup-services.py OUTPUT_DIR EVIDENCE_DIR --only configuration` runs disposable-profile regressions against the packaged browser. It covers the all-off master, each independent service, pending blocker selections, Back, forward dots, skipped Services, Use Defaults, disabled completion, restarts and legacy installed/disabled blockers. Passing `--extension-fixture DIR` also tests a signed KeePassXC package through a loopback Helium-compatible fixture and native Cancel/Add extension prompts. The fixture directory contains `keepassxc.crx`, `manifest.json` and `icon.png`; the report records their hashes. External hostname resolution is blocked, background networking remains enabled, and no password-manager account or vault is used.

Native cancellation downloads no package. A successful one-time installation survives restart with all Helium services still off. Missing permission, unlisted IDs and unrelated unapproved installs are rejected. Failed metadata requests preserve preferences. A subsequent extension-update attempt is rejected locally at the disabled-services URL and makes no fixture request; the test does not wait through the updater’s exponential retries.

The close warning was checked manually in a directly launched disposable arm64 profile: unfinished setup shows the native Leave/Cancel dialog, Cancel retains setup, Leave closes it, Use Defaults finishes without warning, and reopening completed setup closes normally after interaction. ChromeDriver’s classic transport automatically accepts beforeunload dialogs, so its attempted close tests are not native acceptance evidence. The standard browser warning requires prior user interaction and uses browser-controlled wording.

The packaged onboarding, footer and defaults regressions follow the new order and retained password-manager step. They preserve appearance/theme controls, saved search choices, default parity, opt-out persistence, progress navigation, tooltip styling, alert safe areas and fade clearance coverage. The existing browsing/Settings/profile-persistence smoke also checks each service’s provider disclosure. All 78 repository unit tests and component patch lint pass. Both architecture builds, packaged regressions and browsing/Settings/profile-persistence smoke pass; Intel runtime is Rosetta on Apple silicon. The [completion record](../builds/2026-11-14-setup-services.json) binds these results to the source and artifact identities. Task previews and disposable profiles/replay fixtures are removed; reusable source, build outputs, caches, the signed extension fixture and concise evidence remain.

The Apple silicon review preview passed the packaged onboarding flow, default parity, footer and Services configuration checks with the new Privacy step. Both Setup paths enabled access to the tracking list only after service consent. The custom path also verified that Global Privacy Control and Do Not Track defaults are on and that explicit opt-outs are saved.

The follow-up Apple silicon preview verified the revised Global Privacy Control description, clicks on all five Privacy descriptions and six Services descriptions, a click in row padding, and Space activation on the focused switch. The preview framework SHA-256 is `18189f4b31d4c4062d4b98ae76e8435803d8cb5bb8fc4147d1e3ad018334e717`.

Issue #35 remains open for guided/recoverable import and privacy work. Privacy policy work remains last. No browser release or website deployment is part of this change.
