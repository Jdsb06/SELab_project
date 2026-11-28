import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
const path = "src/generated.ts",
    before = readFileSync(path, "utf8");
execFileSync("npm", ["run", "types"], { stdio: "inherit" });
const after = readFileSync(path, "utf8");
writeFileSync(path, before);
if (after !== before)
    throw Error(
        "Generated OpenAPI types drift; run npm run types and commit the output.",
    );
