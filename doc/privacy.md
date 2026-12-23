# Privacy

Apple Health data stays on the iPhone until the app sends selected values to your Home Assistant.

- The webhook secret is stored by the integration in the config entry.
- The iPhone sends metrics only to the webhook URL shown during setup.
- The developer does not receive Health data.
- Only the Health types enabled in the iPhone app are published.
- Workout source, duration, energy, and history are personal health data. Keep Home Assistant access private.
- Sexual activity samples, including optional protection metadata, stay on your Home Assistant. The related sensors and calendar start disabled until **Enable high sensitive sensors (like menstruation or sexual activity)** is on. Keep that access private.
- Menstrual flow samples and cycle dates stay on your Home Assistant. The related sensors and calendar start disabled until that option is on. Keep that access private.
- Diagnostics redact the webhook id and secret.

The iPhone app privacy notes live in [tringler/health-export-for-ha](https://github.com/tringler/health-export-for-ha).
