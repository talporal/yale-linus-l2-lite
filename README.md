# Yale Linus L2 / L2 Lite

Home Assistant custom integration providing native unlatch/open and diagnostic helpers for the Yale Linus L2 Lite.

## Requirements

Configure the built-in **Yale Access Bluetooth** integration first. This integration depends on `yalexs_ble` and reuses its existing BLE connection and credentials. A Bluetooth adapter or ESPHome Bluetooth proxy is required.

## Install with HACS

Add this GitHub repository as a custom **Integration** repository in HACS, install, restart Home Assistant, then add the integration in Settings → Devices & services.

## Migrating an existing manual installation

Back up `custom_components/linus_l2_unlatch` and your Home Assistant configuration. Install the same integration domain through HACS without creating a duplicate config entry. Restart and confirm your existing entities remain present.

## Limitations

Battery percentage and voltage are not verified for L2 Lite. The upstream Yale Access Bluetooth integration must remain configured and working.

## Status

v0.6.0 HACS packaging of the existing v0.5.0 integration; no BLE protocol changes. Hardware compatibility outside the original tested lock is not established.

## v0.7.0 reliability candidate

- 30-second direct status polling, skipped when the shared BLE operation lock is busy or a custom lock command is pending.
- Five-second post-command polling floor and bounded failure backoff (60–300 seconds).
- No synchronous direct status refresh after lock/unlock/open; the next eligible periodic refresh reconciles state.
- Open timing logs split queue, connection and command durations; unknown status warnings are rate-limited.
- Battery probes skip busy BLE sessions. Existing state and battery decoding remain unchanged pending hardware validation.
- Inspired by upstream yalexs-ble v7.2/v10 motion-aware polling; does not replace the Home Assistant dependency or backport the full protocol implementation. An in-flight poll can still delay a command. Hardware testing required before release.

## v0.7.2 unlatch-confirmation candidate

- Observe the validated lock-only BLE status `0x0A` after a custom Open command; publish the lock's `last_unlatched` timestamp and `linus_l2_unlatched` event once per observed command. No new motor commands or polling are added.
- The observer is bounded to 15 seconds, restores the original session callback, and does not claim completion on the early acknowledgement.
- Correct resting state codes to `0x03` (unlocked) and `0x05` (locked), based on observed reports and upstream definitions. Transitional statuses do not overwrite resting state.
- Uses the currently installed Yale BLE library's private session callback; confirmation is limited to custom Open commands on the observed session. Hardware validation is required.
