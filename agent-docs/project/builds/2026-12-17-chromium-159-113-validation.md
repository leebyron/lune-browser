# Chromium 159.0.8154.113 adoption

[Source review](2026-12-17-chromium-159-113.md). The first strict replay rejected the Windows guard around GetExperimentStatus because the new upstream patch already removed the call. Quilt refresh and unmerge removed only that guard and its build_config include from the Windows patch. Core `10c7f2eba` and platform `bc99de4c8` keep the full series.

All three archive hashes matched Imput. Fresh preparation on each host overlay applied 431 Core and 494 platform patches at zero fuzz. All 2,586 compared paths matched across overlays, including patched paths and onboarding resources. Both refreshed Mac PGO profiles matched across overlays. Host tools matched the previous same-architecture inputs. Patch and translation lint passed. The repository suite ran 110 tests with one skip.

Both browser and driver builds passed UI and settings smoke, native toolbar, media, unified grid, address and command checks. Intel ran under Rosetta on Apple silicon. The evidence workspace is `chromium-159-113-release`.

| Target | Development framework SHA-256 |
| --- | --- |
| arm64 | `183efaddd86491d78e30673b1c65735c30125a8e23ffdc3f0a4b87ca18d86368` |
| x86_64 | `58f8a9af62e26085c0125619ae5bca34baab561ac476a81d77ea9c659c2ef423` |
