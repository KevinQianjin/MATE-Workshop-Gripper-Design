# Build, check and package R3

**R3 baseline. Follow the [R4 build instructions](r4_build.md) for the current project and delivery checksums.**

[Documentation index](README.md) · [R3 assembly](r3_assembly.md) · [R3 models](../output/r3/README.md)

Use the Python dependencies in [requirements.txt](../requirements.txt). Run commands from the repository root:

```sh
python scripts/build_r3.py
python scripts/validate_r3.py
python scripts/render_r3.py
python scripts/make_r3_guide.py
python scripts/package_r3.py
```

R3 uses the committed R2 CAD as its baseline. The existing R2 scripts and `output/` files remain available for comparison; R3 outputs are isolated in `output/r3/`. Its dimensions are in [parameters_r3.json](../parameters_r3.json). The shared servo and original linkage dimensions remain in [parameters.json](../parameters.json).

`build_r3.py` exports the complete assembly, 11 part STEPs, 13 part STLs, installed BReps and the build inventory. `validate_r3.py` checks the build's input hashes before checking the new files, so stale baseline inputs cause a failure. The supplied assembly includes 15 printed pieces and reference servo, horn and opening-module fasteners.

The validation covers the original reported faults as well as the repair's installation and fastener paths. It samples closing contact at 0.5-degree intervals for the ideal gear phase and both backlash limits. Each operating-motion sequence begins at a separated/contacting pose, rather than commanding the rigid fingers through each other. Additional overlap below first finger contact is recorded only to bracket the travel limit and test the backup stop.

R3 packaging requires a passing validation report and rejects changed geometry or validation inputs using the report's SHA-256 hashes. It writes `dist/IPX896HV_2DOF_R3.zip` and refreshes `output/r3/SHA256SUMS.txt`. The ZIP contains the complete printable set, assembly guide, reports, relevant source scripts, parameters and licenses. The retained baseline and CAD BReps are included for reproduction; local scratch files and caches are excluded.

The root `DELIVERY_SHA256SUMS.txt` covers the complete current project package. The R3-local `SHA256SUMS.txt` can also be checked from `output/r3/`. Regenerate R2 with its own packaging script when an R2 package is needed; use the R3 package for these fixes.
