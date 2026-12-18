// The npm-locked compiler works without downloading binaries at startup.
import fs from "node:fs";
import { pathToFileURL } from "node:url";
import solc from "solc";

export function compile() {
  const file = new URL("../contracts/PaperProof.sol", import.meta.url);
  const output = JSON.parse(solc.compile(JSON.stringify({
    language: "Solidity",
    sources: { "PaperProof.sol": { content: fs.readFileSync(file, "utf8") } },
    settings: {
      optimizer: { enabled: true, runs: 200 },
      evmVersion: "cancun",
      outputSelection: { "*": { "*": ["abi", "evm.bytecode", "evm.deployedBytecode"] } },
    },
  })));
  const errors = output.errors?.filter(e => e.severity === "error") ?? [];
  if (errors.length) throw new Error(errors.map(e => e.formattedMessage).join("\n"));
  const { abi, evm } = output.contracts["PaperProof.sol"].PaperProof;
  return {
    abi,
    bytecode: "0x" + evm.bytecode.object,
    runtime: "0x" + evm.deployedBytecode.object,
  };
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  fs.mkdirSync("build", { recursive: true });
  fs.writeFileSync("build/PaperProof.json", JSON.stringify(compile(), null, 2));
  console.log("PaperProof.sol", solc.version());
}
