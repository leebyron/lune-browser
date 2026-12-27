# Pending macOS display reads

When a renderer channel closes, Viz can still need a submitted frame or a
queued draw. Keep a secondary reference to each owned display image with
pending readers until the last reader releases it. Retire it on the owning
sequence and check the instance and reader count again before release.
Do not retain unused images or change context-loss handling. Manager
destruction drains remaining references.

Exercise rapid tab closure during scrolling, queued draws, reacquisition,
manager replacement and GPU restart. Check failed Skia reads separately
from visible flashes. Monitor memory after idle and contention in the
process-wide reader table when changing this path. The protection starts
at submission and cannot recover an image already missing at that point.

Track upstream work in [#70](https://github.com/leebyron/lune-browser/issues/70).
