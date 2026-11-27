import { expect, test } from "vitest";
import { parseAmount, formatAmount } from "./money";
test("exact minor units and safe JSON boundary", () => {
    expect(parseAmount("1.01")).toBe(101);
    expect(formatAmount("9007199254740993", "INR")).toBe(
        "INR 90071992547409.93",
    );
    expect(() => parseAmount("90071992547409.92")).toThrow("safe");
    expect(parseAmount("90071992547409.91")).toBe(Number.MAX_SAFE_INTEGER);
    for (const value of ["-1", "1.001", "NaN", "1e3", "0", ""])
        expect(() => parseAmount(value)).toThrow();
    expect(formatAmount(1, "USD")).toBe("USD 0.01");
});
