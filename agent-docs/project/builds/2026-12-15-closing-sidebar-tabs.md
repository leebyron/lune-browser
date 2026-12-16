# Closing regular sidebar tabs

On December 15, 2026, the arm64 preview used main `80bb20ccf` plus
`helium/ui/outgoing-tab-order.patch`. A closing tab stays in the view
tree during its fade. Moving all survivors ahead of it rebuilt child layers
for each move. The preview moves that one tab past the header when the
remaining regular views match model order exactly and no Older rows need
placement. It leaves normal reconciliation and animation handling intact.

## Timing and behavior

Eight counterbalanced pairs of disposable 200-tab sessions each ran four
bursts of three DevTools closes at nominal 80 ms intervals. ScreenCaptureKit
recorded the test window at about 60 Hz. We measured the first frame with
more than 60 changed sidebar pixels above a 12-level channel threshold.
Medians across bursts were 58 ms on main and 42 ms with the patch.
The paired median change was −14.5 ms (range −278 to +67). From the first
tab-model change to visible motion, the paired median change was −14.9 ms
(range −49.9 to +4.2). Median time to settle was 376 vs 372 ms. Bursts
in a launch share browser state.

Earlier tests saw two starts above 250 ms on the preview. Their exact
cause is unknown because those two runs lacked traces. The latest control
also reproduced a long start at 327 ms. Its renderer task containing
pagehide ran for 236 ms with 0.34 ms of thread CPU. The tab model changed
at 241 ms, before sidebar reconciliation. The slowest preview started
at 134 ms with the renderer reply around 77 ms and first reconciliation
at 83 ms. The measured stalls began before the changed code ran.
This does not establish why renderer replies occasionally took longer.

Four more launch pairs tested browser extension removals and Command-W
directly. Median onset for three consecutive Command-W closes fell from
103 to 73 ms. All 80 paired checkpoints matched for settled sidebar pixels,
accessible row positions and selection, model order and group membership.
On the prior input, separate recordings also covered pointer hit testing
during a close, group changes, and session recovery. Tests used local
fixtures on one Apple silicon Mac. Frame timing can vary as successive
closes retarget an animation.

With the Intel build running under Rosetta, three injected Command-W
shortcuts 80 ms apart sometimes closed only two tabs. This happened
on the unmodified control in both repeats and on the preview in the
initial test. Both preview repeats closed all three. With 400 ms between
shortcuts, both builds closed all three. Treat rapid key delivery under
Rosetta as a limitation. Native Intel hardware was not tested.

## Adoption checks

Strict preparation replayed the full series with zero fuzz. The only
changed source, unpinned_tab_container_view.cc, matched the tested
preview byte for byte. Component and UI validation and the tooling test
suite passed. Both architectures built Lune and ChromeDriver and passed
UI, Settings and internal icon smoke tests. Additional disposable copies
verified 200-tab removals, three Command-W closes, Command-2 selection,
group membership and persistence of eight tab identities and three Older
Tabs clocks across two restarts. The Intel build ran under Rosetta.

- arm64 framework SHA-256 `baf1fb9bdb0908c80b5721c5de228a95a1783a9c73b276e871a5a4b4f8a89a8f`
- x86_64 framework SHA-256 `fbec1f653fa0cf5cb66cfab8c3aef63a074717aa867686788c8b83fc8775f167`
- macOS input `922fe2378b8b98d1e8dec601be93c061194ed074`
- Browser lock SHA-256 `453c5c7b6cbfbb9c26159bd83d21be0f47cb827dbc6a36d63147739c83e79ba3`
