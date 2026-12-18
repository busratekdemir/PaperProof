import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { network } from "hardhat";
import { BrowserProvider, ContractFactory, id, ZeroHash } from "ethers";
import { compile } from "../scripts/compile.js";

const first = id("salted-digest-1");
const next = id("salted-digest-2");
let connection, provider, issuer, outsider, registry;

before(async () => {
  connection = await network.create("paperproof");
  provider = new BrowserProvider(connection.provider, undefined, { cacheTimeout: -1 });
  issuer = await provider.getSigner(0);
  outsider = await provider.getSigner(1);
  const { abi, bytecode } = compile();
  registry = await (new ContractFactory(abi, bytecode, issuer)).deploy();
  await registry.waitForDeployment();
});

after(async () => {
  await provider?.destroy();
  await connection?.close();
});

async function rejects(promise, name) {
  await assert.rejects(promise, e => e.revert?.name === name);
}

test("registration fixes the initial version, issuer and block time", async () => {
  const key = id("one");
  const receipt = await (await registry.registerDocument(key, first)).wait();
  const doc = await registry.getDocument(key);
  assert.deepEqual(Array.from(doc), [first, first, BigInt((await receipt.getBlock()).timestamp), 1n, issuer.address, 1n]);
  assert.equal(await registry.verifyCommitment(key, first), true);
  assert.equal(await registry.verifyCommitment(key, next), false);
  await rejects(registry.registerDocument.staticCall(key, next), "AlreadyRegistered");
});

test("unknown and invalid inputs fail closed", async () => {
  const key = id("two");
  assert.equal(await registry.verifyCommitment(key, ZeroHash), false);
  await rejects(registry.registerDocument.staticCall(ZeroHash, first), "InvalidIdentifier");
  await rejects(registry.registerDocument.staticCall(key, ZeroHash), "InvalidCommitment");
  await rejects(registry.getDocument(key), "MissingDocument");
  await rejects(registry.getReferenceHistory(key), "MissingDocument");
  await rejects(registry.addReferenceVersion.staticCall(key, next, 2), "MissingDocument");
  await rejects(registry.revokeDocument.staticCall(key), "MissingDocument");
});

test("only the issuer can register, update or revoke", async () => {
  const key = id("three");
  const other = registry.connect(outsider);
  await rejects(other.registerDocument.staticCall(key, first), "Unauthorized");
  await (await registry.registerDocument(key, first)).wait();
  await rejects(other.addReferenceVersion.staticCall(key, next, 2), "Unauthorized");
  await rejects(other.revokeDocument.staticCall(key), "Unauthorized");
  assert.equal(await other.verifyCommitment(key, first), true);
});

test("enforces consecutive versions and preserves anchor and history", async () => {
  const key = id("four");
  await (await registry.registerDocument(key, first)).wait();
  for (const version of [0, 1, 3]) {
    await rejects(registry.addReferenceVersion.staticCall(key, next, version), "InvalidVersion");
  }
  for (const value of [first, ZeroHash]) {
    await rejects(registry.addReferenceVersion.staticCall(key, value, 2), "InvalidCommitment");
  }
  await (await registry.addReferenceVersion(key, next, 2)).wait();
  const doc = await registry.getDocument(key);
  assert.equal(doc.initial, first);
  assert.equal(doc.current, next);
  assert.equal(doc.version, 2n);
  assert.deepEqual(Array.from(await registry.getReferenceHistory(key)), [first, next]);
  assert.equal(await registry.verifyCommitment(key, first), false);
  assert.equal(await registry.verifyCommitment(key, next), true);
});

test("revocation is final and retains historical evidence", async () => {
  const key = id("five");
  await (await registry.registerDocument(key, first)).wait();
  await (await registry.revokeDocument(key)).wait();
  assert.equal((await registry.getDocument(key)).status, 2n);
  assert.equal(await registry.verifyCommitment(key, first), false);
  assert.deepEqual(Array.from(await registry.getReferenceHistory(key)), [first]);
  await rejects(registry.revokeDocument.staticCall(key), "InactiveDocument");
  await rejects(registry.addReferenceVersion.staticCall(key, next, 2), "InactiveDocument");
  await rejects(registry.registerDocument.staticCall(key, first), "AlreadyRegistered");
});
