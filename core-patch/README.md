# Core patch: live mode-enable resync

This patches LEDMatrix's own `src/display_controller.py` (not part of this
plugin). Without it, flipping a per-mode "enabled" toggle in the settings UI
(e.g. standings, team schedule) only takes effect after a full `ledmatrix`
service restart, because the on-demand mode rotation is built once at plugin
registration time and never re-synced on a live config change.

The patch adds a `_resync_plugin_modes()` method and calls it right after a
plugin's `on_config_change` hot-reload applies. It is a no-op for every
plugin that doesn't define a `.modes` attribute, so it doesn't change the
behavior of any other plugin on your system.

## To apply

    cd /path/to/LEDMatrix
    git apply core-patch/display_controller.patch
    sudo systemctl restart ledmatrix

If `git apply` fails due to local modifications, apply it by hand -- it's a
small, self-contained addition.
