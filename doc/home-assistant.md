# Home Assistant

Apple Health Exporter for HA receives selected readings from the iPhone app Health Export for HA. The iPhone app lives in [tringler/health-export-for-ha](https://github.com/tringler/health-export-for-ha).

## Install

Install with HACS as a custom repository, or copy `custom_components/apple_health_exporter_for_ha` into the Home Assistant configuration folder and restart Home Assistant. The README has the HACS steps.

## Setup

1. Add the **Apple Health Exporter for HA** integration.
2. Enter a name. Home Assistant uses this name for the device.
3. Copy the complete webhook URL and the secret. The copy buttons sit next to both fields.
4. Paste both values into Health Export for HA → **Settings**.
5. Tap **Test connection** in the iPhone app. The status should become Connected.
6. Submit the Home Assistant form. Setup finishes only after that ping succeeds.
7. Choose Health types in the iPhone app and tap **Sync now**.

The webhook URL must be reachable from the iPhone. A local URL works only on the same network unless you expose Home Assistant in another way.

## Options

Open the integration and choose **Configure**.

- **Stale after hours**: sensors become unavailable when the last sync is older than this value. Allowed range is 1 to 168. The default is 36.
- **Enable sensors that have data**: turns on metric sensors that were created from a synced Health value.

## Secret rotation

If the secret is lost or rejected:

1. Open the integration and choose **Reconfigure**, or follow the reauthentication repair.
2. Copy the webhook URL and the new secret.
3. Paste both values into the iPhone app and tap **Test connection**.
4. Submit the Home Assistant form.

The old secret stays valid until the iPhone proves the new secret works.

## Entities

Sensors appear only for metrics present in a sync, plus last-sync and workout sensors. Workouts appear on a calendar. Sexual activity sensors and the sexual activity calendar start disabled. Apple Health stores Sexual Activity as a date and time. A duration appears only when the Health sample has a later end time. Menstrual cycle sensors and the menstrual cycle calendar also start disabled. Last Menstrual Cycle Duration is the number of days between the two newest cycle starts. Activity Rings expose achieved progress, goals, and completion percent.

Numeric readings use two decimal places. Sleep is available in minutes and hours. Age uses years.

## Removal

Delete the config entry, uninstall the integration, and restart Home Assistant if needed. Recorder history is not deleted automatically.

## Troubleshooting

- **Test connection fails:** use the complete webhook URL, including `/api/webhook/...`, and the matching secret. The iPhone must be able to reach Home Assistant.
- **Setup form fails:** finish Home Assistant setup only after Test connection succeeds.
- **No sensors after setup:** open the iPhone app and tap **Sync now**. Sensors are created from the payload, not from the catalog alone.
- **Sensors unavailable:** the last sync is older than **Stale after hours**, or the iPhone has not synced yet.
- **Secret rejected:** rotate the secret and update the iPhone app.
- **Copy buttons missing:** hard-refresh the Home Assistant frontend after installing or updating the integration.
