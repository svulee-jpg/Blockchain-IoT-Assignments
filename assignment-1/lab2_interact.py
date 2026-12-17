"""Lab 2 - talk to the deployed ColdChainEscrow from Python (web3.py v7+).
Set environment variables first (never hard-code keys; use TEST accounts only):
  SEPOLIA_RPC_URL, ESCROW_ADDRESS, ORACLE_TEST_KEY
Save the contract ABI from Remix (Solidity Compiler tab -> ABI button) as ColdChainEscrow.abi.json
"""
import json, os
from web3 import Web3

STATES = ["Created", "Funded", "Delivered", "Refunded"]


def connect():
    w3 = Web3(Web3.HTTPProvider(os.environ["SEPOLIA_RPC_URL"]))
    assert w3.is_connected(), "RPC not reachable"
    escrow = w3.eth.contract(address=Web3.to_checksum_address(os.environ["ESCROW_ADDRESS"]),
                             abi=json.load(open("ColdChainEscrow.abi.json")))
    return w3, escrow


def show_state(w3, escrow):
    print("buyer   :", escrow.functions.buyer().call())
    print("seller  :", escrow.functions.seller().call())
    print("state   :", STATES[escrow.functions.state().call()])
    print("price   :", w3.from_wei(escrow.functions.price().call(), "ether"), "ETH")
    print("breached:", escrow.functions.breached().call())


def send(w3, account, fn):
    """Build, sign and send a contract call; return the receipt."""
    tx = fn.build_transaction({"from": account.address,
                               "nonce": w3.eth.get_transaction_count(account.address)})
    signed = account.sign_transaction(tx)
    receipt = w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(signed.raw_transaction))
    cost_eth = w3.from_wei(receipt.gasUsed * receipt.effectiveGasPrice, "ether")
    print(f"tx {Web3.to_hex(receipt.transactionHash)}  status={receipt.status}  "
          f"gasUsed={receipt.gasUsed}  cost={cost_eth} ETH")
    return receipt


if __name__ == "__main__":
    w3, escrow = connect()
    oracle = w3.eth.account.from_key(os.environ["ORACLE_TEST_KEY"])
    show_state(w3, escrow)
    temp_x10 = 65                                    # 6.5 C, within the limit
    data_hash = Web3.keccak(text="demo batch #1")    # fingerprint of off-chain data
    send(w3, oracle, escrow.functions.reportReading(temp_x10, data_hash))
    send(w3, oracle, escrow.functions.confirmDelivery())
    show_state(w3, escrow)
