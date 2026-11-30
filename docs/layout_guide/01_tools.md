# 1. Tools and installation

## Supported environment on this computer

The project already uses LibreLane 3.0.14. Its pinned Docker image includes the actual desktop/batch executables for Magic, KLayout, Netgen and OpenROAD. `make layout-tools` reuses that image, or pulls it if missing, and installs user-local launchers. The GF180 DRC runner also needs `docopt==0.6.2`; setup installs it into a separate user-local Python directory. No host sudo, system-package replacement, or shell-profile modification is performed.

```sh
make layout-tools
make layout-doctor
make layout-smoke
```

The last command tests real GF180 geometry/extraction/LVS, not merely version strings. Inspect `build/layout_tools/smoke.json` and the referenced run directory. The library-cell extraction currently emits PDK mask-hint warnings; its eight MOS devices still match the library reference. That match does not establish GDS round-trip equality or qualify the entire library.

On a fresh checkout with Docker already usable, first run `make setup` to obtain the pinned PDK, project simulation image, LibreLane frontend and support tools. Docker itself must be supplied by the machine administrator or an existing user-managed installation. The layout image is several GB; ensure storage is available.

## Open each tool

```sh
make layout-magic
make layout-klayout
make layout-openroad
```

The OpenROAD target reads `build/layout/latest/tt_um_daiyan_elisa_tdc.odb`; create a preliminary checkpoint with `make layout-start NETLISTS=prebuilt` if absent. It opens the design for inspection without writing changes. This simple viewer does not load Liberty/SDC; use `make layout-audit` for timing reports.

The equivalent direct commands are:

```sh
./tools/layout magic
./tools/layout klayout
./tools/layout openroad -gui docs/layout_guide/examples/open_checkpoint.tcl
```

`./tools/layout --workdir layout/practice magic` starts Magic in an existing practice directory. Keep `--workdir` before the tool name. The launcher preserves repository paths inside the container, mounts the PDK read-only, and writes files as your Linux user. Magic loads the GF180 D startup file and full `mag` cell geometry, rather than `maglef` abstracts. KLayout receives the installed technology and layer-color files. Tool settings persist under `$TDC_TOOLS_HOME/layout-home` (default `~/.local/share/tdc-tools/layout-home`).

User-local `tdc-layout`, `tdc-magic`, `tdc-klayout`, `tdc-netgen` and `tdc-openroad` launchers are also installed into `~/.local/bin`. To use them in the current terminal:

```sh
export PATH="$HOME/.local/bin:$PATH"
tdc-magic
```

The launchers point to this checkout. Rerun `make layout-tools` if you move the repository. They do not replace unrelated programs named `magic` or `netgen`.

## Linux school VM without sudo

First check whether the school already provides the tools, perhaps through an environment-module command supplied by the course. Then select them explicitly:

```sh
export TDC_LAYOUT_BACKEND=native
export PDK_ROOT="$HOME/.local/share/tdc-tools/pdk"
# If the executables are not on PATH, set these to your actual installed paths:
# export MAGIC="$HOME/eda/bin/magic"
# export KLAYOUT="$HOME/eda/bin/klayout"
# export NETGEN="$HOME/eda/bin/netgen"
# export OPENROAD="$HOME/eda/bin/openroad"
make layout-doctor
make layout-smoke
```

`TDC_LAYOUT_BACKEND` controls these layout launchers. `TDC_BACKEND` controls the existing simulation workflow; they are separate settings. A Python `klayout` package alone is not the desktop KLayout executable. The Netgen needed here is Tim Edwards' circuit-comparison tool, not the similarly named mesh generator.

If native tools are missing and Docker is prohibited, use the [official LibreLane Nix installation](https://librelane.readthedocs.io/en/latest/installation/nix_installation/index.html) with the administrator's supported Nix setup, or obtain course-provided binaries. Magic/Netgen can be built under a user prefix when their compiler/Tcl/Tk/X11 development dependencies are present; KLayout has official Linux packages/build instructions. The [primary references](references.md) identify the projects. This guide does not claim that a complete native physical toolchain was installed on the VM. You can edit on the workstation and transfer your layout sources to the school environment, then run `layout-smoke` there before trusting its results.

If the school permits downloaded executables, the [official LibreLane installation guide](https://librelane.readthedocs.io/en/stable/installation/index.html) also offers a Linux AppImage. Use the pinned release where available, enter its environment, select `TDC_LAYOUT_BACKEND=native`, and rerun the tool checks. That route was not installed or tested here; do not assume a newer bundle has identical APIs.

## Display problems

Use a desktop terminal with `DISPLAY` set. On this workstation the tools use XWayland. The launcher forwards the X11 socket and an existing `XAUTHORITY` cookie, if present, without changing X-server access control. It also supplies host fonts and uses software OpenGL. Do not solve a display problem by running the container as root or globally disabling X access control.

On SSH, enable X forwarding in your SSH client and verify a simple X application first. A container may need `TDC_LAYOUT_HOST_NETWORK=1` to reach an SSH-forwarded localhost display; use that option only in that situation and forward the existing cookie. For a GUI-less VM, batch Magic (`-dnull -noconsole`), KLayout (`-b`) and Netgen still work; inspect the resulting GDS on a desktop.

If a GUI closes immediately, run its direct launcher from a terminal and read the error. A missing PDK path is a configuration error, not permission to use a generic technology file.

Continue with [Magic practice](02_magic_practice.md).
