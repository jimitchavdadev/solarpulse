import { describe, expect, it } from "vitest";
import { badgeClassForFault, calcEfficiency, calcPR, formatSlope } from "../utils/solar";

describe("SolarPulse solar utilities", () => {
  it("computes IEC 61724 performance ratio and handles nighttime/zero bounds", () => {
    expect(calcPR(2100, 2500, 1000)).toBe(0.84);
    expect(calcPR(50, 2500, 5)).toBe(0);
    expect(calcPR(3000, 2500, 1000)).toBe(1.15);
  });

  it("computes AC/DC conversion efficiency safely", () => {
    expect(calcEfficiency(1877, 1955)).toBe(96.01);
    expect(calcEfficiency(100, 0)).toBe(0);
    expect(calcEfficiency(200, 150)).toBe(100);
  });

  it("formats degradation slope and fault badges", () => {
    expect(formatSlope(-0.00612)).toBe("-0.00612 / interval");
    expect(formatSlope(0.0012)).toBe("+0.00120 / interval");
    expect(badgeClassForFault("NONE")).toBe("badge ok");
    expect(badgeClassForFault("INVERTER_TRIP")).toBe("badge err");
    expect(badgeClassForFault("THERMAL_DERATING")).toBe("badge warn");
  });
});
