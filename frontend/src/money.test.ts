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

test("renders signed int64 values and converts INR paise and USD cents", () => {
    expect(formatAmount(9223372036854775807n, "USD")).toBe(
        "USD 92233720368547758.07",
    );
    expect(formatAmount("-9223372036854775808", "INR")).toBe(
        "INR -92233720368547758.08",
    );
    for (const currency of ["INR", "USD"]) {
        expect(formatAmount(parseAmount("0001.1"), currency)).toBe(
            `${currency} 1.10`,
        );
        expect(formatAmount(parseAmount("0.01"), currency)).toBe(
            `${currency} 0.01`,
        );
    }
    expect(() => parseAmount("92233720368547758.07")).toThrow("safe");
});
