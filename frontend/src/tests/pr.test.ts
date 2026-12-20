import { describe, expect, it } from "vitest";

function calcPR(acKw: number, ratedKw: number, irr: number): number {
  const expected = ratedKw * (irr / 1000);
  return expected > 0 ? Math.round((acKw / expected) * 1000) / 1000 : 0;
}

describe("SolarPulse PR calculation", () => {
  it("computes performance ratio", () => {
    expect(calcPR(2100, 2500, 1000)).toBe(0.84);
  });
});
