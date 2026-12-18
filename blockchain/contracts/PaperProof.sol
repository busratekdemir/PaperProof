// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// One local research issuer. Neither photographs, feature vectors nor salts
/// belong here. The mapping key is a digest of a random application identifier.
contract PaperProof {
    enum Status { Unknown, Active, Revoked }

    struct Document {
        bytes32 initial;
        bytes32 current;
        uint64 registeredAt;
        uint64 version;
        address issuer;
        Status status;
    }

    address public registrar;
    mapping(bytes32 => Document) private documents;
    mapping(bytes32 => bytes32[]) private history;

    error Unauthorized();
    error InvalidIdentifier();
    error InvalidCommitment();
    error AlreadyRegistered();
    error MissingDocument();
    error InactiveDocument();
    error InvalidVersion();

    event Registered(bytes32 indexed id, bytes32 commitment, address indexed issuer);
    event VersionAdded(bytes32 indexed id, bytes32 commitment, uint64 version);
    event Revoked(bytes32 indexed id);

    constructor() {
        registrar = msg.sender;
    }

    function registerDocument(bytes32 id, bytes32 commitment) external {
        if (msg.sender != registrar) revert Unauthorized();
        if (id == bytes32(0)) revert InvalidIdentifier();
        if (commitment == bytes32(0)) revert InvalidCommitment();
        if (documents[id].status != Status.Unknown) revert AlreadyRegistered();

        documents[id] = Document(
            commitment, commitment, uint64(block.timestamp), 1, msg.sender, Status.Active
        );
        history[id].push(commitment);
        emit Registered(id, commitment, msg.sender);
    }

    function getDocument(bytes32 id) external view returns (Document memory) {
        if (documents[id].status == Status.Unknown) revert MissingDocument();
        return documents[id];
    }

    function authorized(bytes32 id) private view returns (Document storage doc) {
        doc = documents[id];
        if (doc.status == Status.Unknown) revert MissingDocument();
        if (doc.issuer != msg.sender) revert Unauthorized();
        if (doc.status != Status.Active) revert InactiveDocument();
    }

    function addReferenceVersion(bytes32 id, bytes32 commitment, uint64 version) external {
        Document storage doc = authorized(id);
        if (version != doc.version + 1) revert InvalidVersion();
        if (commitment == bytes32(0) || commitment == doc.current) revert InvalidCommitment();

        doc.current = commitment;
        doc.version = version;
        history[id].push(commitment);
        emit VersionAdded(id, commitment, version);
    }

    function verifyCommitment(bytes32 id, bytes32 commitment) external view returns (bool) {
        Document storage doc = documents[id];
        return doc.status == Status.Active && doc.current == commitment;
    }

    function revokeDocument(bytes32 id) external {
        Document storage doc = authorized(id);
        doc.status = Status.Revoked;
        emit Revoked(id);
    }

    function getReferenceHistory(bytes32 id) external view returns (bytes32[] memory) {
        if (documents[id].status == Status.Unknown) revert MissingDocument();
        return history[id];
    }
}
