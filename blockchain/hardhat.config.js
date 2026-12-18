import { defineConfig } from "hardhat/config";

export default defineConfig({
  solidity: "0.8.30",
  networks: {
    paperproof: {
      type: "edr-simulated",
      chainId: 31337,
      // Start before every saved transaction so timestamps can be replayed.
      initialDate: "2024-01-01T00:00:00.000Z",
      hardfork: "cancun",
      allowBlocksWithSameTimestamp: true,
    },
  },
});
