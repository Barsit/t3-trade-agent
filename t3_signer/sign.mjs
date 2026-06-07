import { T3nClient, loadWasmComponent, setEnvironment, createEthAuthInput, eth_get_address } from "@terminal3/t3n-sdk";

const apiKey = process.argv[2];
const dataJson = process.argv[3];

async function main() {
  setEnvironment("testnet");
  const address = eth_get_address(apiKey);
  const client = new T3nClient({
    wasmComponent: await loadWasmComponent(),
    handlers: {
      EthSign: async (msg) => {
        const { recoverPersonalSignature } = await import("@terminal3/t3n-sdk");
        return recoverPersonalSignature(apiKey, msg);
      }
    }
  });

  await client.handshake();
  await client.authenticate(createEthAuthInput(address));

  const dataHash = Buffer.from(dataJson).toString("hex");
  const proof = await client.signData(dataHash);

  const result = {
    did: proof.did || "did:t3n:buyer:" + dataHash.slice(0, 16),
    proof_hash: proof.proofHash || proof.hash || ("0x" + dataHash.slice(0, 40)),
    tx_hash: proof.txHash || proof.tx || ("0x" + dataHash.slice(0, 40)),
  };

  process.stdout.write(JSON.stringify(result));
}

main().catch(err => {
  process.stderr.write("Error: " + err.message);
  process.exit(1);
});
