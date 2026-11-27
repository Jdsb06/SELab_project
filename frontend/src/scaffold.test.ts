import { expect, test } from "vitest";
test("strict browser integer support", () =>
    expect(BigInt("9007199254740993")).toBe(9007199254740993n));
