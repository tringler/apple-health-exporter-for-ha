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
- **Enable sensors that have data**: turns on optional metric sensors after the iPhone has synced a value for them.
- **Enable high sensitive sensors (like menstruation or sexual activity)**: turns on the sexual activity and menstrual cycle sensors and calendars.

## Secret rotation

If the secret is lost or rejected:

1. Open the integration and choose **Reconfigure**, or follow the reauthentication repair.
2. Copy the webhook URL and the new secret.
3. Paste both values into the iPhone app and tap **Test connection**.
4. Submit the Home Assistant form.

The old secret stays valid until the iPhone proves the new secret works.

## Entities

Home Assistant creates a sensor for every Health type the iPhone app can select, plus last-sync, workout, activity ring, sexual activity, and menstrual cycle sensors. Default metrics start enabled. Other metric sensors start disabled until you enable them, or until **Enable sensors that have data** turns on the ones that already have a synced value. Sensors without data stay unknown. Workouts appear on a calendar. Sexual activity sensors and the sexual activity calendar start disabled until **Enable high sensitive sensors (like menstruation or sexual activity)** is on. Apple Health stores Sexual Activity as a date and time. A duration appears only when the Health sample has a later end time. Menstrual cycle sensors and the menstrual cycle calendar also start disabled until that option is on. Last Menstrual Cycle Duration is the number of days between the two newest cycle starts. Activity Rings expose achieved progress, goals, and completion percent.

Numeric readings use two decimal places. Counts, heart rates, durations, walking distances, sound levels, power, blood glucose, water, scores, kilocalories, blood pressure, and age use whole numbers. Sleep hours, weight, percentages, temperatures, speeds, and underwater depth keep two decimal places. Sleep is available in minutes and hours. Age uses years. Category and profile sensors such as Headache, Blood Type, and Skin Type show readable labels instead of HealthKit numbers.

## Removal

Delete the config entry, uninstall the integration, and restart Home Assistant if needed. Recorder history is not deleted automatically.

## Troubleshooting

- **Test connection fails:** use the complete webhook URL, including `/api/webhook/...`, and the matching secret. The iPhone must be able to reach Home Assistant.
- **Setup form fails:** finish Home Assistant setup only after Test connection succeeds.
- **Sensors stay unknown:** open the iPhone app and tap **Sync now**. Catalog sensors exist after setup, and values appear after the first successful sync.
- **Sensors unavailable:** the last sync is older than **Stale after hours**, or the iPhone has not synced yet.
- **Secret rejected:** rotate the secret and update the iPhone app.
- **Copy buttons missing:** hard-refresh the Home Assistant frontend after installing or updating the integration.
