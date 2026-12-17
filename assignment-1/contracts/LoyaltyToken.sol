// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";

/// Simple loyalty token: the deployer receives the whole supply
/// and distributes it to customers.
contract LoyaltyToken is ERC20 {
    constructor() ERC20("AITU Loyalty Point", "ALP") {
        _mint(msg.sender, 1_000_000 * 10 ** decimals());
    }
}
