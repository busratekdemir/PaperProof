FROM node:24-bookworm-slim
WORKDIR /app/blockchain
COPY package*.json ./
RUN npm ci
COPY hardhat.config.js ./
COPY contracts/ contracts/
COPY scripts/ scripts/
CMD ["node", "node_modules/hardhat/dist/src/cli.js", "node", "--network", "paperproof", "--hostname", "0.0.0.0", "--port", "18545"]
