export function parseAmount(value: string): number {
    if (!/^\d+(\.\d{1,2})?$/.test(value))
        throw Error("Enter a positive amount with at most two decimal places.");
    const [major, minor = ""] = value.split(".");
    const amount = BigInt(major) * 100n + BigInt(minor.padEnd(2, "0"));
    if (amount <= 0n) throw Error("Amount must be positive.");
    if (amount > BigInt(Number.MAX_SAFE_INTEGER))
        throw Error(
            "Amount exceeds the safe browser limit (Number.MAX_SAFE_INTEGER minor units).",
        );
    return Number(amount);
}
export function formatAmount(
    value: string | number | bigint,
    currency: string,
): string {
    const amount = BigInt(value);
    const absolute = amount < 0n ? -amount : amount;
    return `${currency} ${amount < 0n ? "-" : ""}${absolute / 100n}.${(absolute % 100n).toString().padStart(2, "0")}`;
}
