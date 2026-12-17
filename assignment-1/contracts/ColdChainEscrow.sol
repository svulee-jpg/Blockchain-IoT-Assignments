// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// Payment-on-delivery escrow for a refrigerated shipment.
/// Temperatures are stored x10 because Solidity has no decimals (8.0 C = 80).
contract ColdChainEscrow {
    enum State { Created, Funded, Delivered, Refunded }

    address public immutable buyer;
    address public immutable seller;
    address public immutable oracle;
    int256  public immutable maxTempX10;
    uint256 public price;
    bool    public breached;
    State   public state;

    event Funded(uint256 amount);
    event Reading(int256 tempX10, bytes32 dataHash);
    event Settled(State outcome, uint256 amount);

    constructor(address _seller, address _oracle, int256 _maxTempX10) {
        buyer = msg.sender;
        seller = _seller;
        oracle = _oracle;
        maxTempX10 = _maxTempX10;
    }

    function fund() external payable {
        require(msg.sender == buyer && state == State.Created, "not allowed");
        require(msg.value > 0, "no value");
        price = msg.value;
        state = State.Funded;
        emit Funded(msg.value);
    }

    /// dataHash = fingerprint of the off-chain batch of sensor readings
    function reportReading(int256 tempX10, bytes32 dataHash) external {
        require(msg.sender == oracle && state == State.Funded, "not allowed");
        if (tempX10 > maxTempX10) breached = true;
        emit Reading(tempX10, dataHash);
    }

    function confirmDelivery() external {
        require(msg.sender == buyer || msg.sender == oracle, "not allowed");
        require(state == State.Funded, "wrong state");
        address payee = breached ? buyer : seller;
        state = breached ? State.Refunded : State.Delivered;   // effects before interaction
        uint256 amount = price;
        price = 0;
        (bool ok, ) = payable(payee).call{value: amount}("");
        require(ok, "transfer failed");
        emit Settled(state, amount);
    }
}
