# Apple Health Exporter for HA

Apple Health Exporter for HA is a Home Assistant custom integration that receives selected Apple Health data from the iPhone app. iPhone App is not published, yet.

The integration is `local_push`. The app posts to a Home Assistant webhook created by this integration.

## Requirements

- Home Assistant 2026.12.0 or newer
- [HACS](https://hacs.xyz/) or the Home Assistant Marketplace if you install from this repository
- An iPhone with Apple Health
- The Health Export for HA iPhone app

<!-- ha-marketplace:exclude-start -->

## Install with HACS

This repository is a HACS custom integration. It is not in the default HACS store.

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=tringler&repository=apple-health-exporter-for-ha&category=integration)

1. Open **HACS** or **Marketplace**.
2. Open the three-dot menu and choose **Custom repositories**.
3. Add `https://github.com/tringler/apple-health-exporter-for-ha` with category **Integration**.
4. Search for **Apple Health Exporter for HA**, install it, and restart Home Assistant if a restart is requested.
5. Add the integration as described below.

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=apple_health_exporter_for_ha)

## Manual install

1. Copy `custom_components/apple_health_exporter_for_ha` to the Home Assistant `custom_components` folder.
2. Restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

## Setup

1. In Home Assistant, go to **Settings → Devices & services → Add integration** and choose **Apple Health Exporter for HA**. It recommended to perform this on iPhone for the next steps.
2. During setup a webhook and secret will be displayed.
3. Copy the complete webhook URL and the secret.
4. Open Health Export for HA on iPhone, paste both values in **Settings**, and tap **Test connection**.
5. Submit the Home Assistant form only after the connection test succeeds.
6. In the iPhone app, choose the Health types and tap **Sync now**.

Use a webhook URL the iPhone can reach. Keep the webhook URL and secret private.

Options:

- **Stale after hours** marks sensors unavailable when the iPhone has not synced for that long. The default is 36 hours.
- **Enable sensors that have data** turns on optional sensors after the app has synced a value for them.
- **Enable high sensitive sensors** turns on high sensitive sensors after the app has synced a value for them.

If the secret is forgotten, reconfigure the integration to rotate it, then paste the new secret into the iPhone app and test the connection again.

## Remove

1. Delete the Apple Health Exporter for HA config entry in Home Assistant.
2. Uninstall the integration from HACS, or delete `custom_components/apple_health_exporter_for_ha`.
3. Restart Home Assistant if it still lists the integration.

Data already stored in Home Assistant history stays until you remove it from the recorder.

## License

This project is licensed under the [MIT License](LICENSE).
