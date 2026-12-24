<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=03a9f4&height=200&section=header&text=Crunchyroll&fontSize=44&fontColor=ffffff&fontAlignY=40&desc=Home%20Assistant%20custom%20integration%20for%20Crunchyroll%20-%20monitor%20watch%20progress%2C%20watchlists%2C...&descAlignY=68&descSize=18" alt="Crunchyroll Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# Crunchyroll

<!-- ha-marketplace:exclude-start -->
[![CI](https://github.com/FaserF/ha-crunchyroll/actions/workflows/ci.yml/badge.svg)](https://github.com/FaserF/ha-crunchyroll/actions/workflows/ci.yml)
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-crunchyroll/latest/crunchyroll.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-crunchyroll/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-crunchyroll?style=flat-square)](https://github.com/FaserF/ha-crunchyroll/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-crunchyroll.svg?style=flat-square)](LICENSE)
[![Home Assistant Marketplace (fka HACS)](https://img.shields.io/badge/HA-Marketplace-blue.svg?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-crunchyroll&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=crunchyroll)
[![Documentation](https://img.shields.io/badge/docs-Astro_Starlight-blue.svg?style=flat-square)](https://faserf.github.io/ha-crunchyroll/)
<!-- ha-marketplace:exclude-end -->

Home Assistant custom integration for Crunchyroll - monitor watch progress, watchlists, simulcasts, and release calendar schedules with native API automations and actions.

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [📖 Docs](https://faserf.github.io/ha-crunchyroll/) | [✨ Features](#-features) | [📦 Installation](#-installation) | [🐛 Issues](https://github.com/FaserF/ha-crunchyroll/issues) |
| [🏠 All HA Projects](https://fabiseitz.de/ha) | [🤝 Contributing](#-contributing) | [❤️ Support](#-support-this-project) | [📄 License](#-license) |
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Website, Live Demo & Documentation

> Explore the website & interactive documentation at **[https://faserf.github.io/ha-crunchyroll/](https://faserf.github.io/ha-crunchyroll/)** — featuring full-text search, dark/light mode, configuration guides, and FAQ.

[🛡️ Security](https://faserf.github.io/ha-crunchyroll/security/)
<!-- readme:docs-end -->

<!-- readme:auto-start -->

## 🏗️ Architecture Overview

Home Assistant custom integration for Crunchyroll - monitor watch progress, watchlists, simulcasts, and release calendar schedules with native API automations and actions. (`v1.1.1-dev0`)

- **Type:** `ha-integration`
- **Repository:** `https://github.com/FaserF/ha-crunchyroll`
- **HA Domain:** `crunchyroll` (`cloud_polling`)
- **Detected CLI Flags:** 3 option(s)

## 📋 Prerequisites

- Home Assistant `2025.1.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace (fka HACS)** or copy `custom_components/crunchyroll` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **Crunchyroll**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `email` | `config:user, config:reauth_confirm, options:init` | `string/auto` | Email or Username |
| `password` | `config:user, config:reauth_confirm, options:init` | `string/auto` | Password |
| `profile_id` | `config:profile, options:init` | `string/auto` | Profile |
| `privacy_accepted` | `config:privacy` | `string/auto` | I understand and accept this data processing |
| `sentinel_issues_opt_in` | `config:privacy` | `string/auto` | Optional: Share redacted error & diagnostic reports via HA Sentinel |
| `sentinel_analytics_opt_in` | `config:privacy` | `string/auto` | Optional: Share anonymous usage counters via HA Sentinel |
| `scan_interval` | `options:init` | `option` | Update Interval (seconds, min. 3600) |
| `locale` | `options:init` | `option` | Content Locale |
| `preferred_audio_language` | `options:init` | `option` | Preferred Audio Language |
| `auto_remove_watched_from_watchlist` | `options:init` | `option` | Automatically remove watched anime from watchlist on sync |

## 🔌 Services & Endpoints

**Home Assistant Services:** `crunchyroll.add_to_custom_list`, `crunchyroll.add_to_watchlist`, `crunchyroll.create_custom_list`, `crunchyroll.get_custom_list_items`, `crunchyroll.get_episodes`, `crunchyroll.get_history`, `crunchyroll.get_movies`, `crunchyroll.get_popular`, `crunchyroll.get_seasons`, `crunchyroll.get_series_details`, `crunchyroll.get_similar`, `crunchyroll.get_simulcasts`, `crunchyroll.get_up_next`, `crunchyroll.get_watchlist`, `crunchyroll.mark_as_watched`, `crunchyroll.remove_from_custom_list`, `crunchyroll.remove_from_watchlist`, `crunchyroll.search`, `crunchyroll.switch_profile`, `crunchyroll.update_playhead`

## 🔗 Automatic FaserF Ecosystem Connectors

| Connector | Protocol | Integration |
| :--- | :--- | :--- |
| **Home Assistant Supervisor / Core** | `native` | Standardized `faserf-ha-templates` / `faserf-addon-sdk` lifecycle & repairs |

## 🛠️ Troubleshooting

- `cannot_connect`: Failed to connect to Crunchyroll servers.
- `invalid_auth`: Invalid email/username or password.
- `invalid_url`: Invalid URL format.
- `no_results`: No matching results found. Please adjust your search.
- `privacy_required`: Please confirm the data processing notice to continue.
- `timeout`: Connection timed out. Please try again.
- `unknown`: Unexpected error occurred.

<!-- readme:auto-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-crunchyroll** (or add `https://github.com/FaserF/ha-crunchyroll` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`crunchyroll`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://fabiseitz.de/ha](https://fabiseitz.de/ha)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://github.com/sponsors/FaserF](https://github.com/sponsors/FaserF)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤖 Autonomous Agent Commands

Interact with `faserf-hermes-agent[bot]` in issues and pull requests:

- `@faserf-hermes-agent review` — Request an on-demand automated code review.
- `@faserf-hermes-agent resolve` — Request autonomous investigation and bugfix PR generation.
- `@faserf-hermes-agent help` — Display supported commands and capabilities.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-crunchyroll/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
