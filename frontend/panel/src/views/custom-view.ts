import { html, type TemplateResult } from "lit";
import {
  type AutoOverviewState,
  fmtNumber,
  fmtRelative,
  fmtValue,
  type HaRepoMeta,
  type OverviewHassApi,
  renderAsyncView,
  renderStandardPanel,
  type StandardPanelDiagnosticItem,
  type StandardPanelHealthItem,
  type StandardPanelKpi,
  type StandardPanelOptions,
} from "@faserf/ha-ui";

export type StdSection = NonNullable<StandardPanelOptions["activeSection"]>;

export interface StandardViewCallbacks {
  activeSection: StdSection;
  onSectionChange: (section: StdSection) => void;
  onRefresh: () => void;
}

interface HassEntityState {
  entity_id: string;
  state: string;
  last_updated?: string;
  attributes?: Record<string, unknown>;
}

const SERVICE_COUNT = 20;

function getDomainEntities(hass: OverviewHassApi | undefined): HassEntityState[] {
  const states = (hass as { states?: Record<string, HassEntityState> } | undefined)?.states ?? {};
  return Object.values(states).filter((s) => s.entity_id.toLowerCase().includes("crunchyroll"));
}

function mapHealthStatus(state: string): StandardPanelHealthItem["status"] {
  const v = state.toLowerCase();
  if (v === "unavailable" || v === "error") return "err";
  if (v === "unknown") return "unknown";
  return "ok";
}

export function buildCrunchyrollSummary(hass: OverviewHassApi | undefined, overview: AutoOverviewState) {
  const entities = getDomainEntities(hass);
  const premiumEntity = entities.find((e) => e.entity_id.includes("premium"));
  const watchlistEntity = entities.find((e) => e.entity_id.includes("watchlist"));
  const streamsEntity = entities.find((e) => e.entity_id.includes("devices_streams"));
  const sortedUpdates = entities
    .map((e) => e.last_updated)
    .filter((t): t is string => Boolean(t))
    .sort();
  const latestUpdate = sortedUpdates[sortedUpdates.length - 1];

  return {
    entities,
    deviceCount: Object.keys(overview.devices ?? {}).length,
    isPremium: premiumEntity?.state === "on",
    hasPremiumState: Boolean(premiumEntity),
    watchlistCount: watchlistEntity ? Number.parseInt(watchlistEntity.state, 10) : null,
    activeStreams: streamsEntity ? Number.parseInt(streamsEntity.state, 10) : null,
    latestUpdate,
  };
}

export function renderCustomView(
  meta: HaRepoMeta,
  hass?: OverviewHassApi,
  overview?: AutoOverviewState,
  callbacks?: StandardViewCallbacks,
): TemplateResult {
  const state: AutoOverviewState = overview ?? { loading: false, error: "", entities: [], devices: {}, query: "", platformFilter: "all", expandedEntityIds: {} };
  const activeSection: StdSection = callbacks?.activeSection ?? "status";
  const summary = buildCrunchyrollSummary(hass, state);

  return html`
    <div class="ha-tab-enter std-view-wrap">
      ${renderAsyncView(
        {
          loading: state.loading,
          error: state.error || undefined,
          data: { summary },
          isEmpty: () => false,
          errorHeading: "Unable to load Crunchyroll data",
          retryLabel: "Retry",
        },
        {
          skeletonCount: 4,
          onRetry: () => callbacks?.onRefresh(),
          renderData: ({ summary: s }: { summary: typeof summary }) => {
            const kpis: StandardPanelKpi[] = [
              {
                id: "entities",
                label: "Tracked Entities",
                value: fmtNumber(s.entities.length),
                sub: `${fmtNumber(s.deviceCount)} device(s)`,
              },
              {
                id: "watchlist",
                label: "Watchlist Items",
                value: s.watchlistCount !== null && Number.isFinite(s.watchlistCount) ? fmtNumber(s.watchlistCount) : "—",
                sub: "Saved series & movies",
                tone: "accent",
              },
              {
                id: "premium",
                label: "Membership",
                value: s.hasPremiumState ? (s.isPremium ? "Premium" : "Free") : "—",
                sub: s.activeStreams !== null && Number.isFinite(s.activeStreams)
                  ? `${fmtNumber(s.activeStreams)} active stream(s)`
                  : "Account status",
                tone: s.isPremium ? "ok" : "neutral",
              },
              {
                id: "updated",
                label: "Last Update",
                value: s.latestUpdate ? fmtRelative(s.latestUpdate) : "—",
                sub: `${fmtNumber(SERVICE_COUNT)} automation services`,
              },
            ];

            const health: StandardPanelHealthItem[] = s.entities.map((e: HassEntityState) => ({
              id: e.entity_id,
              label: String(e.attributes?.friendly_name ?? e.entity_id),
              status: mapHealthStatus(e.state),
              detail: `${e.entity_id} · ${fmtValue(e.state)}`,
              updatedAt: e.last_updated,
            }));

            const diagnostics: StandardPanelDiagnosticItem[] = [
              { label: "Domain", value: meta.domain },
              { label: "Version", value: meta.version },
              { label: "Entities", value: s.entities.length },
              { label: "Devices", value: s.deviceCount },
              { label: "Services", value: SERVICE_COUNT },
              { label: "Premium Active", value: s.hasPremiumState ? (s.isPremium ? "Yes" : "No") : "—" },
              { label: "Last Updated", value: s.latestUpdate ? fmtRelative(s.latestUpdate) : "—" },
            ];

            return renderStandardPanel({
              title: meta.name,
              subtitle: "Watchlist, simulcasts, release calendar, media player, and profile status",
              version: meta.version,
              githubRepo: meta.githubRepo || "FaserF/ha-crunchyroll",
              activeSection,
              onSectionChange: callbacks?.onSectionChange,
              onRefresh: callbacks?.onRefresh,
              kpis,
              health,
              diagnostics,
              configContent: html`
                <div class="ha-std-card">
                  <p class="std-config-copy">
                    Manage credentials, profile selection, and polling settings in Home Assistant integration options.
                  </p>
                  <div class="std-config-actions">
                    <a class="std-link-btn" href="/config/integrations/integration/crunchyroll">
                      Open Integration Settings
                    </a>
                  </div>
                </div>
              `,
              aboutContent: html`
                <p class="std-config-copy">
                  Connects your Crunchyroll watchlist, simulcasts, custom lists, release calendar, and media player controls to Home Assistant.
                </p>
              `,
            });
          },
        },
      )}
    </div>
  `;
}
