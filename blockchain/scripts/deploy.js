// Deploy on the dedicated Hardhat instance or replay its signed transaction log.
// Never rebuild commitments from the mutable image database.
import { readFileSync, writeFileSync, existsSync, mkdirSync, renameSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { Contract, JsonRpcProvider, Transaction, getCreateAddress, keccak256, toQuantity } from "ethers";
import { compile } from "./compile.js";

const url = process.env.PAPERPROOF_RPC_URL || "http://127.0.0.1:18545";
const dir = process.env.PAPERPROOF_CHAIN_STATE || fileURLToPath(new URL("../state", import.meta.url));
const descriptor = join(dir, "deployment.json");
const journal = join(dir, "transactions.jsonl");
const provider = new JsonRpcProvider(url, undefined, { cacheTimeout: -1, batchMaxCount: 1 });
const rpc = (method, ...params) => provider.send(method, params);
const chainId = 31337;
const { abi, bytecode, runtime } = compile();
mkdirSync(dir, { recursive: true });
if (Number(await rpc("eth_chainId")) !== chainId || !(await rpc("web3_clientVersion")).toLowerCase().includes("hardhat")) {
  throw Error("PaperProof requires a dedicated local Hardhat chain (31337).");
}
const signer = await provider.getSigner(0);
const issuer = signer.address;
const address = getCreateAddress({ from: issuer, nonce: 0 });
const codeHash = keccak256(runtime);
const records = existsSync(journal)
  ? readFileSync(journal, "utf8").split("\n").filter(Boolean).map(line => JSON.parse(line))
  : [];

async function replay({raw, timestamp}, nonce) {
  const tx = Transaction.from(raw);
  if (tx.from !== issuer || tx.chainId !== BigInt(chainId) || tx.nonce !== nonce ||
      tx.value !== 0n || (nonce ? tx.to !== address : tx.to !== null || tx.data !== bytecode)) {
    throw Error("Unexpected transaction in PaperProof journal at nonce " + nonce);
  }
  if (nonce >= count) {
    await rpc("evm_setNextBlockTimestamp", timestamp);
    await rpc("eth_sendRawTransaction", raw);
  }
  const r = await provider.getTransactionReceipt(tx.hash);
  if (!r || r.status !== 1 || (await r.getBlock()).timestamp !== timestamp) {
    throw Error("Inconsistent PaperProof history at nonce " + nonce);
  }
}

const count = await provider.getTransactionCount(issuer);
let deployment;
if (existsSync(descriptor)) {
  deployment = JSON.parse(readFileSync(descriptor));
  if (deployment.codeHash !== codeHash || deployment.address !== address || deployment.issuer !== issuer ||
      count > records.length + 1) {
    throw Error("Chain, build or journal mismatch. Check the PaperProof state volume.");
  }
  await replay(deployment, 0);
  for (let i=0; i<records.length; i++) await replay(records[i], i+1);
} else {
  if (count || records.length) throw Error("Lost deployment descriptor. Check the PaperProof state volume.");
  const timestamp = Math.floor(Date.now() / 1000);
  await rpc("evm_setNextBlockTimestamp", timestamp);
  const hash = await rpc("eth_sendTransaction", {
    from: issuer, data: bytecode, gas: toQuantity(2_000_000), gasPrice: toQuantity(2_000_000_000),
  });
  const tx = await provider.getTransaction(hash);
  const receipt = await provider.getTransactionReceipt(hash);
  if (receipt?.status !== 1 || receipt.contractAddress !== address) throw Error("Deployment failed");
  const raw = Transaction.from(tx).serialized;
  if (keccak256(raw) !== hash) throw Error("Invalid deployment signature");
  deployment = { address, issuer, chainId, abi, codeHash, hash, raw, timestamp, gas: Number(receipt.gasUsed) };
  writeFileSync(descriptor + ".tmp", JSON.stringify(deployment));
  renameSync(descriptor + ".tmp", descriptor);
}
const contract = new Contract(address, abi, provider);
if (await provider.getCode(address) !== runtime || await contract.registrar() !== issuer) {
  throw Error("Unexpected contract or issuer.");
}
// Resume wall-clock times after replay (the initial Hardhat date is fixed).
const now = Math.floor(Date.now() / 1000);
if ((await provider.getBlock("latest")).timestamp < now) {
  await rpc("evm_mine", now);
}
console.log(JSON.stringify({ address, chainId, txHash: deployment.hash, gas: deployment.gas, restored: Math.max(0, records.length+1-count) }));
provider.destroy();
