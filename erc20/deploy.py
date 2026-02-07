#!/usr/bin/env python3
"""
ERC20 Token Deploy Script for Besu Network
"""

from web3 import Web3
import json

# Connect to Besu node
w3 = Web3(Web3.HTTPProvider('http://localhost:8545'))

# Check connection
if not w3.is_connected():
    print("❌ Could not connect to Besu node!")
    exit(1)

print(f"✅ Connected to Besu network")
print(f"   Chain ID: {w3.eth.chain_id}")
print(f"   Block Number: {w3.eth.block_number}")

# Pre-funded account (from genesis)
PRIVATE_KEY = "0x8f2a55949038a9610f50fb23b5883af3b4ecb3c3bb792cbcefbd1542c692be63"
account = w3.eth.account.from_key(PRIVATE_KEY)
print(f"   Deployer: {account.address}")
print(f"   Balance: {w3.from_wei(w3.eth.get_balance(account.address), 'ether')} ETH")

# Read compiled contract
with open('ERC20_sol_ERC20.abi', 'r') as f:
    abi = json.load(f)

with open('ERC20_sol_ERC20.bin', 'r') as f:
    bytecode = f.read()

# Create contract
ERC20 = w3.eth.contract(abi=abi, bytecode=bytecode)

# Deploy parameters
TOKEN_NAME = "BESU WORKSHOP"
TOKEN_SYMBOL = "BWS"
TOKEN_DECIMALS = 2

print(f"\n📦 Deploying ERC20 Token...")
print(f"   Name: {TOKEN_NAME}")
print(f"   Symbol: {TOKEN_SYMBOL}")
print(f"   Decimals: {TOKEN_DECIMALS}")

# Build transaction
nonce = w3.eth.get_transaction_count(account.address)
tx = ERC20.constructor(TOKEN_NAME, TOKEN_SYMBOL, TOKEN_DECIMALS).build_transaction({
    'from': account.address,
    'nonce': nonce,
    'gas': 2000000,
    'gasPrice': 0,
    'chainId': w3.eth.chain_id
})

# Sign and send
signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
print(f"   TX Hash: {tx_hash.hex()}")

# Wait for receipt
receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
contract_address = receipt.contractAddress
print(f"\n✅ Contract deployed successfully!")
print(f"   Contract Address: {contract_address}")
print(f"   Gas Used: {receipt.gasUsed}")

# Create contract instance
token = w3.eth.contract(address=contract_address, abi=abi)

# Test: Check token info
print(f"\n📊 Token Info:")
print(f"   Name: {token.functions.name().call()}")
print(f"   Symbol: {token.functions.symbol().call()}")
print(f"   Decimals: {token.functions.decimals().call()}")
print(f"   Total Supply: {token.functions.totalSupply().call()}")

# Test: Mint tokens
print(f"\n💰 Minting tokens...")
recipient = "0x627306090abaB3A6e1400e9345bC60c78a8BEf57"
mint_amount = 10000000  # 100,000.00 tokens (2 decimals)

nonce = w3.eth.get_transaction_count(account.address)
mint_tx = token.functions.mint(recipient, mint_amount).build_transaction({
    'from': account.address,
    'nonce': nonce,
    'gas': 200000,
    'gasPrice': 0,
    'chainId': w3.eth.chain_id
})

signed_mint = w3.eth.account.sign_transaction(mint_tx, PRIVATE_KEY)
mint_hash = w3.eth.send_raw_transaction(signed_mint.raw_transaction)
mint_receipt = w3.eth.wait_for_transaction_receipt(mint_hash)

print(f"   Minted {mint_amount} tokens to {recipient}")
print(f"   TX Hash: {mint_hash.hex()}")

# Check balances
balance = token.functions.balanceOf(recipient).call()
total_supply = token.functions.totalSupply().call()
print(f"\n📊 After Mint:")
print(f"   Balance of {recipient[:10]}...: {balance}")
print(f"   Total Supply: {total_supply}")

# Test: Transfer tokens
print(f"\n🔄 Transferring tokens...")
sender_key = "0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3"
sender = w3.eth.account.from_key(sender_key)
receiver = "0xf17f52151EbEF6C7334FAD080c5704D77216b732"
transfer_amount = 5000000  # 50,000.00 tokens

nonce = w3.eth.get_transaction_count(sender.address)
transfer_tx = token.functions.transfer(receiver, transfer_amount).build_transaction({
    'from': sender.address,
    'nonce': nonce,
    'gas': 200000,
    'gasPrice': 0,
    'chainId': w3.eth.chain_id
})

signed_transfer = w3.eth.account.sign_transaction(transfer_tx, sender_key)
transfer_hash = w3.eth.send_raw_transaction(signed_transfer.raw_transaction)
transfer_receipt = w3.eth.wait_for_transaction_receipt(transfer_hash)

print(f"   Transferred {transfer_amount} tokens from {sender.address[:10]}... to {receiver[:10]}...")
print(f"   TX Hash: {transfer_hash.hex()}")

# Final balances
print(f"\n📊 Final Balances:")
print(f"   {sender.address[:10]}...: {token.functions.balanceOf(sender.address).call()}")
print(f"   {receiver[:10]}...: {token.functions.balanceOf(receiver).call()}")

print(f"\n🎉 All tests completed successfully!")
print(f"\n📝 Contract Details (save these!):")
print(f"   Contract Address: {contract_address}")
print(f"   ABI: ./ERC20_sol_ERC20.abi")
