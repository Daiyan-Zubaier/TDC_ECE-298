# Primary references

The guide was checked against the repository's installed tools and pinned PDK. Online documentation can describe newer releases; use the installed command help and PDK files when an option differs.

- [Magic command reference](https://analogicus.com/magic/commands.html): editor commands, hierarchy, ports and export.
- [Magic extraction how-to](https://opencircuitdesign.com/magic/howto.html): batch extraction, including a GF180 example.
- [Magic extraction options](https://www.opencircuitdesign.com/magic/commandref/ext.html): distinctions between extraction modes and version changes.
- [Magic resistance-extraction tutorial](https://opencircuitdesign.com/magic/tutorials/tut8.html): the historical `ext2sim`/`extresist` flow; compare with the installed version.
- [Magic extresist command](https://www.opencircuitdesign.com/magic/commandref/extresist.html): RC extraction controls and the version-specific change to `tolerance`.
- [Magic ext2spice command](https://www.opencircuitdesign.com/magic/commandref/ext2spice.html): SPICE output, ports, hierarchy and separate LVS/RC settings.
- [Netgen reference](https://opencircuitdesign.com/netgen/reference.html): LVS command structure and comparison behavior.
- [KLayout documentation](https://www.klayout.de/doc.html): GUI, layout views, macros and report databases.
- [LibreLane installation](https://librelane.readthedocs.io/en/stable/installation/index.html): supported tool environment options.
- [LibreLane Nix installation](https://librelane.readthedocs.io/en/latest/installation/nix_installation/index.html): native environment setup when available on the machine.
- [LibreLane newcomer guide](https://librelane.readthedocs.io/en/latest/getting_started/newcomers/index.html): runs, state files and visual inspection.
- [LibreLane built-in flows](https://librelane.readthedocs.io/en/latest/reference/flows.html): enabled stages and the limits of a flow completion message.
- [GF180 7-track physical specification](https://gf180mcu-pdk.readthedocs.io/en/latest/digital/standard_cells/gf180mcu_fd_sc_mcu7t5v0/spec/physical.html): library implementation context.
- [GF180 N-well rules](https://gf180mcu-pdk.readthedocs.io/en/latest/physical_verification/design_manual/drm_07_05.html): different-potential spacing and deep-well connectivity.
- [GF180 physical verification manual](https://gf180mcu-pdk.readthedocs.io/en/latest/physical_verification/design_man.html): the broader manufacturing/reliability rules.
- [Tiny Tapeout analog requirements](https://tinytapeout.com/specs/analog/): interface/submission overview; distinguish process-specific sections.

The actual local KLayout DRC runner and its options are under `$PDK_ROOT/gf180mcuD/libs.tech/klayout/tech/drc/`. The actual Netgen setup is under `libs.tech/netgen/`. The installed LibreLane 3.0.14 configuration definitions were inspected for `EXTRA_GDS`, `EXTRA_SPICE_MODELS` and `MANUAL_GLOBAL_PLACEMENTS` while preparing the examples.

The expanded routing instructions were also checked against the installed `librelane --help` for `--from`, `--with-initial-state` and `--save-views-to`. The block extraction helper was exercised on both the installed delay-cell `.mag` and the practice-exported GDS. The GDS exercise was compared with Netgen and simulated at two timesteps; see `tool_verification.json` for that limited scope. No complete TDC routing/signoff result is implied by these exercises.
