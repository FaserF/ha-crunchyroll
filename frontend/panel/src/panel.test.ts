import { describe, expect, it } from "vitest";
import { resolveInitialPanelRoute } from "@faserf/ha-ui";
import { buildCrunchyrollSummary } from "./views/custom-view";

describe("ha-crunchyroll", () => {
  it("resolves initial panel route", () => {
    expect(resolveInitialPanelRoute({ startTab: "overview" }, "")).toEqual({
      tab: "overview",
      sysTab: "config",
    });
  });

  it("reads premium, watchlist, and streams from hass states", () => {
    const summary = buildCrunchyrollSummary(
      {
        states: {
          "binary_sensor.crunchyroll_premium": {
            entity_id: "binary_sensor.crunchyroll_premium",
            state: "on",
          },
          "sensor.crunchyroll_watchlist": {
            entity_id: "sensor.crunchyroll_watchlist",
            state: "14",
          },
          "sensor.crunchyroll_devices_streams": {
            entity_id: "sensor.crunchyroll_devices_streams",
            state: "2",
          },
        },
      } as never,
      { loading: false, error: "", entities: [], devices: {}, query: "", platformFilter: "all", expandedEntityIds: {} },
    );
    expect(summary.isPremium).toBe(true);
    expect(summary.watchlistCount).toBe(14);
    expect(summary.activeStreams).toBe(2);
  });
});
