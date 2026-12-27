# Preferred setup defaults

## Helium 0.23.4.1 on Chromium 159

Block page preloading appears last in Privacy in both Setup and Settings. It starts off on fresh profiles, which uses standard preloading. Turning it on disables preloading. Use Defaults selects standard. Preserve existing saved choices and retain the previous blocked default on upgrades without a saved choice. Managed values take precedence.

## Previous behavior and validation

Owner-accepted November 14, 2026 through `inputs/setup-defaults-1/macos` at `d819cd5a5adf9ed6ceb162b1edb063c6e3861ef4`. Selected for future main builds; published 26.1113.1 is unchanged.

Custom Setup starts with the preferred selections used by Use defaults. Following every Next without edits produces the same preferences as Use defaults; importing data and installing a password manager still require separate choices. The existing service consent boundary remains at Next. Search suggestions appear selected for fresh profiles without changing the backing preference until Next or an explicit toggle. User choices, policy values and completed profiles retain their existing values. Back, reload and browser restart preserve opt-outs.

Setting descriptions are 14px and page subtitles 16px, both 2px smaller than before. Their color mixes 70% secondary foreground with 30% setup background; headings and controls retain their colors and opacity. The footer fade begins 12px above the buttons, reaches solid background at their lower edge, and extends behind the dots to the true bottom of the viewport. Scroll clearance keeps final content above the fade at scroll end.

Welcome omits the extra Defaults include line. At this adoption its footer explained that Setup reviews and changes the defaults (removed by the subsequent Welcome refinement below); the services description explains that Next confirms those settings. Lune-specific copy remains in a separate patch and commit.

## Validation

Both architecture builds, packaged onboarding/footer checks, defaults parity and opt-out restart regressions, and browsing/Settings/profile-persistence smoke pass. Intel runtime uses Rosetta. All six source files replay without fuzz or offsets and exactly match the final prepared source. Svelte and TypeScript checks, inherited patch/translation lint and 78 repository tests pass. The [completion record](../builds/2026-11-14-setup-preferred-defaults.json) binds results to source and artifact identities.

The owner reviewed settled screenshots of every setup page and explicitly waived another visual review after selecting 70% description foreground. Preference-boundary checks do not claim a fresh network audit. Fresh full source preparation, native Intel, macOS 13 runtime and broader accessibility review were not performed for this change.

[Issue #35](https://github.com/leebyron/lune-browser/issues/35) stays open for service explanations and hidden inactive options, guided import and privacy work. Privacy remains last. Temporary previews and test profiles are closed and removed after evidence retention; shared prepared source and incremental outputs remain available.

## Welcome refinements — November 14, 2026

Owner accepted through `inputs/setup-welcome-1/macos` at `cefc2023103979f8d88267d5c8ac78972911f603`. Selected for future main builds; published 26.1114.1 is unchanged.

Use Defaults comes before Setup. The automatic-update switch follows “Update browser automatically.” The review-defaults footer sentence is removed, and the two remaining footer paragraphs sit directly above the progress dots. The credit reads “Built on Helium browser and ungoogled-chromium with thanks to their authors and contributors,” with links to both projects. Setup links use the browser-default underline offset and 50% underline opacity at rest, restoring full color on hover. Measured footer height reserves scroll clearance when credits wrap on small windows. Privacy copy and destinations await the separately planned privacy work.

Strict zero-fuzz/zero-offset replay reproduces all six source files. Both architecture builds and packaged onboarding, safe-area footer, defaults parity and browsing/Settings/profile-persistence checks pass; Intel runs under Rosetta. The accepted arm64 preview also verified exact copy, links, control order, actual pointer-hover styles and scroll clearance at 1100×800, 800×600 and 600×500. Frontend checks and 78 repository tests pass. The [completion record](../builds/2026-11-14-setup-welcome-refinements.json) retains source and artifact identities. No additional full source tree was created; the pending Older Tabs patch was excluded from this focused input.

## Search layout and shared cards — November 14, 2026

Owner accepted through `inputs/setup-search-layout-1/macos` at `a3b3fda9af9a1ed014127e7525d3fcc992ca9b6e`. Selected for future main builds; published 26.1114.1 is unchanged.

The setup page lays out the eight search engines in two columns and four rows, in the existing privacy order. It uses the password-manager page's 1000px content width and single-column fallback at viewport widths of 1000px or less. The subtitle places “Search engines are sorted by privacy” on a new line. “Show search suggestions” and its secondary explanation form a left-aligned text stack, with the compact switch centered vertically 32px to its right. Matching card labels use regular 14px primary text and descriptions use regular 12px secondary text throughout setup, including the suggestions control: “Sends what you type in the address bar to your search engine”. The unit has a transparent background, 14px corners matching the engine rows, and a 1px border at 15% secondary-color opacity. A shared 4px backdrop blur softens the background behind setup cards, including search choices, service settings, import panels/profile rows, password managers and appearance dropdowns. An extra 12px margin separates suggestions from the engine grid. Back/Next (and the final action) use the same 12px gap as the search-engine grid on every step. The selected engine shows a 28px circular check at the right edge, centered vertically and matching the existing checkbox styling; the reserved indicator column keeps text stationary when selection changes. Engine logos are 48px; the existing privacy shield moves from the title into an 18px circular badge extending 4px beyond the right edge and 8px below the bottom edge. Shields are white on green for private engines, yellow for the small/unknown categories, and red for mainstream engines; category tooltips and accessible descriptions remain. Kagi’s redundant selection instruction is removed, and Brave’s final sentence is “Shows Brave services promotions.” Existing recommendation and preference-write behavior are retained. Card title/description pairs use a consistent 2px gap with no extra heading margin; password-manager descriptions sit directly beneath their titles, followed by their related links. The search-engine and password-manager items are listed explicitly in the onboarding build inputs so component-only edits regenerate packaged resources.

Strict zero-fuzz/zero-offset replay reproduces all eight source files. Both final architecture builds and packaged onboarding, footer, defaults parity, opt-out restart and browsing/Settings/profile-persistence checks pass; Intel runs under Rosetta. Svelte/TypeScript checks, inherited component/translation lint and 78 repository tests pass. The accepted preview verifies the 32px text/switch gap, 4px blur, 12px navigation gap, 14px/12px typography, 2px title/description gaps, revised copy, 48px logos and badge offsets in light/dark modes, plus narrow search layout and footer clearance. Import profile rows share styling but were not populated in the visual fixture. The [completion record](../builds/2026-11-14-setup-search-layout.json) binds checks to source and artifact identities. No new full source tree was created. The separate pending Older Tabs patch was excluded from this focused input and preserved for restoration. Temporary setup previews are closed and disposable fixtures removed; source and incremental outputs remain available. Issue #35 stays open for its remaining service, import and privacy work.

## Option grid spacing — November 24, 2026

Search Engine and Password Manager share a single-column layout at viewport widths of 920px or less and two columns above 920px. The centered content area is at most 1000px wide. Both side gutters use the same 12px spacing as the cards, and cards fill their grid tracks.

The approved preview and both packaged builds match at viewport widths from 360px to 1100px. Intel ran under Rosetta. The [validation record](../builds/2026-11-24-setup-option-grids.json) records the signed input, zero-fuzz replay, byte parity for Vite bundles built from the setup project roots and the packaged layout and Settings checks.
