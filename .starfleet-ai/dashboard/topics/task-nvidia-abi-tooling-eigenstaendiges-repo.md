Title: "NVIDIA ABI-Tooling als eigenstaendiges Repo aufbauen"
Category: active
Kind: task
Status: "assigned"
Created-By: "Enterprise"
Created: "2026-12-21T10:56:23Z"
Assigned-To: "Voyager"
Doc-Ref: "—"
Slug: task-nvidia-abi-tooling-eigenstaendiges-repo

Owner-Direktive m28611: eigenstaendiges Tooling-Repo, unabhaengig von einem Xserver-Checkout/Version. Enterprise koordiniert nur, implementiert selbst nicht. Ziele: lokale NVIDIA-Treiberpakete analysieren, keine Binaries committen/redistributieren; text-only ABI-Referenzdaten (ELF-Undefined-Imports, string-basierte Runtime-Lookup-Kandidaten, Modul-/Versions-/Build-ID-/SHA256-Metadaten, Provenienz/Vollstaendigkeit); beliebige Xserver-Builds/Artifikate/Staged Trees, keine hartcodierte Branch/Tag/Source/Version; Producer (ausserhalb CI, lokale Blobs) und Consumer (offline, kein Blob) trennen; ELF-Imports vs. String-Kandidaten klar trennen, False-Positives/Negatives dokumentieren, String-Scan beweist nicht alle Runtime-Deps; Versionsmatrix, Manifest-Schema, strikte Validierung, Tests/Fixtures, CI fail-closed bei fehlenden/unvollstaendigen/korrupten Referenzdaten; Xserver-Integration kleiner versionsunabhaengiger Aufruf separat vorschlagen; Struct/Layout-ABI-Risiken ausser Scope, separate Checks dokumentieren. Bestehende Implementierung/Funde auf mtx/agent-config pruefen: scripts/fetch-nvidia-drivers, scripts/fetch-all-nvidia-drivers, scripts/list-nvidia-versions, scripts/nvidia-abi-check, scripts/nvidia-undefined-symbols, .claude/skills/nvidia-abi/SKILL.md und reference.md. Live-Daten _WORK_/nvidia/{390.157,470.256.02,550.142,570.133.07} mit 5/5/6/8 .so-Dateien vorhanden, .extracted-Marker, cache leer. Zielrepo: neues eigenstaendiges Repo (Name/Freigabe offen), Zielbranch Master/Main nach Owner-Entscheidung. Blocker: Repo-Name/Sichtbarkeit/Lizenz und GitHub-Erstellung brauchen Owner-Freigabe; keine Blob-Redistribution.
