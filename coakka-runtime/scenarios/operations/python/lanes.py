"""Local data-plane exercises. A real deployment sends grants over a trusted channel."""

import secrets
from pathlib import Path
from time import monotonic

import coakka_v2_connector as rt


def terminal(wait, identity, direction):
    deadline = monotonic() + 5
    sequence = 0
    while monotonic() < deadline:
        state = wait(
            identity, direction, sequence, max(1, int((deadline - monotonic()) * 1000))
        )
        if state.terminal:
            return state
        sequence = state.update_sequence
    raise TimeoutError(f"no terminal for {identity}")


def transfer(sender, receiver, source, destination, digest, *, reject):
    identity = secrets.token_hex(16)
    token = secrets.token_hex(32)
    size = source.stat().st_size
    receiver.prepare_receive(
        rt.FileReceiveSpec(identity, token, destination, size, digest)
    )
    sender.submit_send(
        rt.FileSendSpec(
            identity,
            token,
            "127.0.0.1",
            receiver.bound_port,
            source,
            size,
            digest,
            3000,
        )
    )
    send = rt.FileTransferDirection.SEND
    receive = rt.FileTransferDirection.RECEIVE
    sent = terminal(sender.wait_transfer, identity, send)
    # A sender can reject its source before making any TCP connection.
    # Retire the unused receive reservation instead of waiting for a peer.
    if sent.result == rt.FileTransferResult.SOURCE_CHANGED:
        receiver.cancel(identity, receive)
    received = terminal(receiver.wait_transfer, identity, receive)
    print("transfer", sent.result.name, received.result.name)
    if reject:
        early = (
            sent.result == rt.FileTransferResult.SOURCE_CHANGED
            and received.state == rt.FileTransferState.CANCELED
        )
        if (
            (not early and received.result != rt.FileTransferResult.INTEGRITY_MISMATCH)
            or sent.completed
            or destination.exists()
        ):
            raise RuntimeError("corrupt transfer was not refused")
    elif not (
        sent.completed and received.completed and received.committed_offset == size
    ):
        raise RuntimeError("file transfer failed")
    sender.forget(identity, send)
    receiver.forget(identity, receive)


def files(root: Path, digest: bytes):
    if len(digest) != 32:
        raise ValueError("expected 32 digest bytes")
    source = root / "input.bin"
    with rt.FileLane.open() as sender, rt.FileLane.open() as receiver:
        transfer(sender, receiver, source, root / "output.bin", digest, reject=False)
        wrong = bytes([digest[0] ^ 1]) + digest[1:]
        transfer(sender, receiver, source, root / "rejected.bin", wrong, reject=True)


def pressure(root: Path):
    def reserve(lane, identity):
        lane.prepare_receive(
            rt.FileReceiveSpec(
                identity, secrets.token_hex(32), root / identity, 1, bytes(32)
            )
        )

    def retire(lane, identity):
        direction = rt.FileTransferDirection.RECEIVE
        lane.cancel(identity, direction)
        state = terminal(lane.wait_transfer, identity, direction)
        if state.state != rt.FileTransferState.CANCELED:
            raise RuntimeError("cancellation not observed")
        lane.forget(identity, direction)

    with rt.FileLane.open(rt.FileLaneConfig(queue_capacity=1)) as lane:
        reserve(lane, "first")
        try:
            reserve(lane, "overflow")
        except rt.FileLaneError as error:
            if error.status != rt.CoakkaStatus.ERR_WOULD_BLOCK:
                raise
            print("full", error.status, "prepared", lane.stats().prepared_receives)
        else:
            raise RuntimeError("unexpected spare capacity")
        retire(lane, "first")
        reserve(lane, "next")
        retire(lane, "next")
        stats = lane.stats()
        if stats.retained_records or stats.prepared_receives:
            raise RuntimeError("outstanding transfers")
        print("canceled", stats.canceled_transfers)


def stream():
    expected = [b"frame-1", b"frame-2", b"frame-3"]
    frames = iter(expected)
    received = []

    def source(destination):
        payload = next(frames, None)
        if payload is None:
            return rt.StreamSourceSignal.END
        destination[: len(payload)] = payload
        return rt.StreamSourceFrame(len(payload))

    def consume(data, _metadata):
        # The memoryview is valid only during this call.
        if len(received) >= len(expected):
            raise RuntimeError("unexpected extra frame")
        received.append(bytes(data))

    publish = rt.StreamDirection.PUBLISH
    subscribe = rt.StreamDirection.SUBSCRIBE
    with rt.StreamLane.open() as publisher, rt.StreamLane.open() as subscriber:
        token = secrets.token_hex(32)
        publisher.prepare_publish(
            rt.StreamPublishSpec("orders", token, 1, 1024, source)
        )
        subscriber.subscribe(
            rt.StreamSubscribeSpec(
                "orders",
                token,
                "127.0.0.1",
                publisher.bound_port,
                1,
                1024,
                4096,
                consume,
                3000,
            )
        )
        sent = terminal(publisher.wait_session, "orders", publish)
        read = terminal(subscriber.wait_session, "orders", subscribe)
        if not sent.completed or not read.completed or received != expected:
            raise RuntimeError(
                f"unexpected stream {sent.result} {read.result} {received}"
            )
        publisher.forget("orders", publish)
        subscriber.forget("orders", subscribe)
        publisher.prepare_publish(
            rt.StreamPublishSpec("idle", secrets.token_hex(32), 1, 1024, source)
        )
        publisher.cancel("idle", publish)
        canceled = terminal(publisher.wait_session, "idle", publish)
        if canceled.state != rt.StreamState.CANCELED:
            raise RuntimeError("expected a canceled stream")
        publisher.forget("idle", publish)
        print("frames", read.frames, "idle", canceled.state.name)
