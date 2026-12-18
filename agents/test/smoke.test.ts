// M01: the TypeScript test runner works, so M07's agent tests have a home.
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";

describe("agents test harness", () => {
  it("runs TypeScript tests", () => {
    expect(1 + 1).toBe(2);
  });

  it("runs on a Node version Omega supports (22.18 or later)", () => {
    const [major, minor] = process.versions.node.split(".").map(Number);
    expect(major > 22 || (major === 22 && minor >= 18)).toBe(true);
  });

  it("shares the package version with the Python side", () => {
    const pkg = JSON.parse(readFileSync("package.json", "utf-8"));
    const pyproject = readFileSync("pyproject.toml", "utf-8");
    expect(pyproject).toContain(`version = "${pkg.version}"`);
  });
});
