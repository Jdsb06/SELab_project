import { readdirSync, readFileSync } from "node:fs";
const bytes = readdirSync("dist/assets").reduce(
    (sum, name) => sum + readFileSync("dist/assets/" + name).length,
    0,
);
if (bytes > 350000) throw Error(`Bundle ${bytes} exceeds 350000 byte budget`);
console.log(`Bundle ${bytes}/350000 bytes`);
