"""Automatic retains are not lost when a write fails: the plugin resends a failed write
(#5218), asks the server to retry an operation it failed (#5591), and stops appending to a
bank that keeps no document text (#5599)."""

import json
import types
from pathlib import Path

import pytest
from conftest import FakeClient, plugin
from hindsight_client_api.exceptions import ApiException


class FlakyClient(FakeClient):
    """Fails the next ``failures`` retains with ``error``; records every attempt."""

    def __init__(self, failures: int = 0, error: Exception | None = None, op_status: str = "completed"):
        super().__init__()
        self.failures, self.error = failures, error or ConnectionError("server unreachable")
        self.attempts: list[dict] = []
        self.op_status = op_status
        self.retried: list[str] = []
        self.document_available = True
        self.document_text: dict[tuple[str, str], str] = {}
        self.document_reads: list[tuple[str, str]] = []
        self.documents = types.SimpleNamespace(get_document=self._get_document)
        self.operations = types.SimpleNamespace(
            get_operation_status=self._get_operation_status, retry_operation=self._retry_operation
        )

    async def aretain_batch(self, **kwargs):
        self.attempts.append(kwargs)
        if self.failures:
            self.failures -= 1
            raise self.error
        self.retains.append(kwargs)
        self.document_text[(kwargs["bank_id"], kwargs["document_id"])] = kwargs["items"][0]["content"]
        return types.SimpleNamespace(operation_id=kwargs.get("operation_id"), operation_ids=None)

    async def _get_document(self, bank_id, document_id):
        self.document_reads.append((bank_id, document_id))
        content = self.document_text.get((bank_id, document_id))
        if not self.document_available or content is None:
            raise ApiException(status=404, reason="Not Found")
        return types.SimpleNamespace(
            id=document_id, bank_id=bank_id, original_text=content, content_hash="test-hash", memory_unit_count=1
        )

    async def _get_operation_status(self, bank_id, operation_id):
        return types.SimpleNamespace(status=self.op_status)

    async def _retry_operation(self, bank_id, operation_id):
        self.retried.append(operation_id)
        self.op_status = "pending"
        return types.SimpleNamespace(success=True)


def _contents(calls: list[dict]) -> list[list[str]]:
    return [[m["content"] for m in json.loads(call["items"][0]["content"])] for call in calls]


def test_a_failed_retain_is_resent_with_the_next_one(provider):
    """#5218: the buffer had already moved on, so the failed turn was gone for good."""
    client = FlakyClient(failures=1)
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("first", "one")
    instance._retain_queue.join()
    instance.sync_turn("second", "two")
    instance.shutdown()

    assert _contents(client.retains) == [["User: first", "Assistant: one"], ["User: second", "Assistant: two"]]
    # The resend reuses the failed attempt's operation_id: if the server did get it, it is a replay.
    assert client.attempts[0]["operation_id"] == client.retains[0]["operation_id"]
    assert client.retains[0]["operation_id"] != client.retains[1]["operation_id"]


def test_a_failed_retain_is_resent_at_shutdown(provider):
    client = FlakyClient(failures=1)
    instance, _ = provider({}, client=client)
    instance.sync_turn("only turn", "reply")
    instance._retain_queue.join()
    instance.shutdown()

    assert _contents(client.retains) == [["User: only turn", "Assistant: reply"]]


def test_a_retain_that_can_never_succeed_is_not_resent(provider, hermes_env):
    client = FlakyClient(failures=1, error=ApiException(status=422, reason="Unprocessable"))
    instance, _ = provider({}, client=client)
    instance.sync_turn("bad", "turn")
    instance._retain_queue.join()
    instance.sync_turn("good", "turn")
    instance.shutdown()

    assert _contents(client.retains) == [["User: good", "Assistant: turn"]]
    dead_letters = list((hermes_env / "hindsight" / "unsent-retains" / "dead-letter").glob("*.json"))
    assert len(dead_letters) == 1
    assert "bad" in dead_letters[0].read_text(encoding="utf-8")

def test_a_retain_is_kept_in_the_durable_outbox_after_too_many_attempts(provider, hermes_env, monkeypatch):
    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_RETAIN_MAX_ATTEMPTS", 2)
    client = FlakyClient(failures=2)
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("lost", "turn")
    instance._retain_queue.join()
    instance.sync_turn("second", "turn")
    instance._retain_queue.join()
    instance.shutdown()

    assert _contents(client.retains) == [["User: second", "Assistant: turn"]]
    outbox_files = list((hermes_env / "hindsight" / "unsent-retains").glob("*.json"))
    assert len(outbox_files) == 1
    record = json.loads(outbox_files[0].read_text(encoding="utf-8"))
    assert "lost" in record["retain"]["item"]["content"]
    assert record["retain"]["failures"] == 2

def test_an_operation_the_server_failed_is_retried_there(provider):
    """#5591: a server-side "failed" counted as done, and the turn was lost."""
    client = FlakyClient(op_status="failed")
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("first", "one")
    instance._retain_queue.join()
    instance.sync_turn("second", "two")  # the writer checks the first op before sending this one
    instance.shutdown()

    assert client.retried == [client.retains[0]["operation_id"]]


def test_a_completed_operation_is_not_retried(provider):
    client = FlakyClient(op_status="completed")
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("first", "one")
    instance._retain_queue.join()
    instance.sync_turn("second", "two")
    instance.shutdown()

    assert client.retried == []
    assert len(instance._unsettled_retain_ops) <= 1  # the first op is settled and forgotten


def test_server_retries_stop_at_the_limit(provider, hermes_env, monkeypatch):
    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_SERVER_RETRY_LIMIT", 1)
    client = FlakyClient(op_status="failed")
    client._retry_operation_orig = client._retry_operation

    async def _retry_and_fail_again(bank_id, operation_id):
        await client._retry_operation_orig(bank_id, operation_id)
        client.op_status = "failed"

    client.operations.retry_operation = _retry_and_fail_again
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    for i in range(4):
        instance.sync_turn(f"turn {i}", "reply")
        instance._retain_queue.join()
    instance.shutdown()

    first_op = client.retains[0]["operation_id"]
    assert client.retried.count(first_op) == 1
    dead_letters = list((hermes_env / "hindsight" / "unsent-retains" / "dead-letter").glob("*.json"))
    assert len(dead_letters) == 4
    assert any(first_op in path.read_text(encoding="utf-8") for path in dead_letters)

def test_a_bank_without_document_text_stops_getting_appends(provider):
    """#5599: every append after the session's first was refused and its turns lost."""
    refused = ApiException(status=400, reason="Bad Request")
    refused.body = json.dumps(
        {"detail": "update_mode='append' is not supported when document text storage (store_document_text) is disabled"}
    )
    client = FlakyClient(failures=1, error=refused)
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("refused", "append")
    instance._retain_queue.join()
    instance.sync_turn("later", "turn")
    instance.shutdown()

    rescued, later = client.retains
    assert _contents([rescued]) == [["User: refused", "Assistant: append"]]
    assert "update_mode" not in rescued["items"][0]
    assert rescued["document_id"] != client.attempts[0]["document_id"]  # its own document
    # Later turns use the non-append path: a per-process document, rewritten whole each time.
    assert "update_mode" not in later["items"][0]
    assert later["document_id"] == instance._document_id


def test_ops_are_not_kept_for_a_wait_that_is_turned_off(provider):
    """#6548: with the prefetch wait off nothing ever cleared these, one per turn for the session."""
    client = FlakyClient(op_status="pending")
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("first", "one")
    instance._retain_queue.join()

    assert instance._pending_retain_ops == set()
    assert instance._unsettled_retain_ops  # the retry watch (#5591) still holds the op
    instance.shutdown()


def test_the_status_line_says_when_saves_fail(provider, monkeypatch):
    """#6819: the line said "saving to memory…" on every turn while every write failed."""
    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_RETAIN_MAX_ATTEMPTS", 2)
    lines: list[str] = []
    client = FlakyClient(failures=2)
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client, status_callback=lines.append)
    instance.sync_turn("first", "one")  # fails once: kept for a resend
    instance._retain_queue.join()
    instance.sync_turn("second", "two")  # the resend fails too: dropped
    instance._retain_queue.join()
    instance.sync_turn("third", "three")
    instance._retain_queue.join()
    instance.sync_turn("fourth", "four")
    instance.shutdown()

    assert [line.split(" — ", 1)[1] for line in lines] == [
        "saving to memory…",
        "couldn't save to memory yet, will retry (1 waiting)",
        "couldn't save to memory yet, will retry (1 waiting)",
        "couldn't save to memory yet, will retry (1 waiting)",
    ]


def test_a_required_pre_compress_checkpoint_is_stored_synchronously_before_compaction(provider):
    """#6449: Hermes' strict compression gate needs a v2 provider that saves before it compacts."""
    instance, client = provider()
    messages = [{"role": "user", "content": "my cat is Miso ✓"}, {"role": "assistant", "content": "noted"}]

    assert plugin.HindsightMemoryProvider.pre_compress_checkpoint_api_version == 2
    assert instance.on_pre_compress(messages) == ""  # best effort: turns are already retained
    assert client.retains == []

    assert instance.on_pre_compress(messages, require_checkpoint=True) == ""
    instance.on_pre_compress(messages, require_checkpoint=True)  # a retried compaction
    first, again = client.retains
    assert first["retain_async"] is False
    assert first["document_id"] == again["document_id"]  # same messages, same document
    assert first["document_id"].startswith("session-1-checkpoint-")
    assert json.loads(first["items"][0]["content"]) == messages
    assert "checkpoint:pre-compress" in first["items"][0]["tags"]


def test_a_failed_required_checkpoint_raises_so_hermes_keeps_the_transcript(provider):
    instance, _ = provider(client=FlakyClient(failures=1, error=ApiException(status=400)))
    with pytest.raises(ApiException):
        instance.on_pre_compress([{"role": "user", "content": "x"}], require_checkpoint=True)


def test_a_message_that_is_not_plain_json_still_checkpoints(provider):
    """A raise here would block every compression of the conversation, retries included."""
    instance, client = provider()
    instance.on_pre_compress([{"role": "user", "content": [object()]}], require_checkpoint=True)
    assert len(client.retains) == 1


def test_a_run_that_cannot_write_refuses_a_required_checkpoint(provider):
    instance, client = provider(agent_context="kanban")
    with pytest.raises(RuntimeError):
        instance.on_pre_compress([{"role": "user", "content": "x"}], require_checkpoint=True)
    assert client.retains == []


class HangingClient(FlakyClient):
    """Each retain takes longer than shutdown waits, like a slow LLM extraction (#6915)."""

    def __init__(self, hang: float):
        super().__init__()
        self.hang = hang

    async def aretain_batch(self, **kwargs):
        import asyncio

        await asyncio.sleep(self.hang)
        return await super().aretain_batch(**kwargs)


def test_retains_unsent_at_exit_are_sent_by_the_next_session(provider, monkeypatch):
    """#6915: shutdown waited 10s, then dropped whatever was still queued."""
    import hindsight_hermes as plugin

    warnings: list[str] = []
    slow = HangingClient(hang=0.5)
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=slow, warning_callback=warnings.append)
    for n in range(3):
        instance.sync_turn(f"turn {n}", "reply")
    with monkeypatch.context() as patch:
        patch.setattr(plugin.threading.Thread, "join", lambda self, timeout=None: None)  # shutdown gives up at once
        instance.shutdown()

    assert warnings and "durable outbox for the next session" in warnings[0]
    nxt = FlakyClient()
    second, _ = provider({"prefetch_waits_for_retain": False}, client=nxt)
    second.shutdown()
    # A set: the retain in flight at exit may land in both sessions, a replay by design.
    sent = {c[0] for c in _contents(slow.retains + nxt.retains)}
    assert sent == {"User: turn 0", "User: turn 1", "User: turn 2"}


def test_a_backlog_left_by_a_down_server_survives_exit(provider, hermes_env):
    """The comment on #6915: an hour of turns failed while the server was down, then Hermes quit."""
    down = FlakyClient(failures=10_000)
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=down)
    for n in range(3):
        instance.sync_turn(f"turn {n}", "reply")
        instance._retain_queue.join()
    instance.shutdown()
    assert down.retains == []
    # Simulate that the backoff window elapsed while the provider was offline.
    for path in (hermes_env / "hindsight" / "unsent-retains").glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        record["retain"]["next_attempt_at"] = 0
        path.write_text(json.dumps(record), encoding="utf-8")

    up = FlakyClient()
    second, _ = provider({"prefetch_waits_for_retain": False}, client=up)
    second.shutdown()
    assert [c[0] for c in _contents(up.retains)] == ["User: turn 0", "User: turn 1", "User: turn 2"]
    # The resend keeps each retain's operation_id, so one the server did get is a replay.
    assert down.attempts[0]["operation_id"] == up.retains[0]["operation_id"]


def _spool_one(provider, hermes_env) -> list[Path]:
    """Leave one unsent retain on disk, as a session that quit with the server down would."""
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=FlakyClient(failures=10_000))
    instance.sync_turn("left over", "reply")
    instance._retain_queue.join()
    instance.shutdown()
    return list((hermes_env / "hindsight" / "unsent-retains").glob("*.json"))


@pytest.mark.parametrize("garbage", ["not json", "5", '[{"item": 1}]'])
def test_an_unreadable_spool_file_is_skipped(provider, hermes_env, garbage):
    (spooled,) = _spool_one(provider, hermes_env)
    spooled.write_text(garbage)
    up = FlakyClient()
    second, _ = provider({}, client=up)
    second.shutdown()

    assert up.retains == []  # skipped, and the session still started


def test_a_spool_file_is_sent_by_one_session_only(provider, hermes_env):
    """The gateway starts one provider per chat: only the first to claim a file sends it."""
    _spool_one(provider, hermes_env)
    first, second = FlakyClient(), FlakyClient()
    a, _ = provider({}, client=first)
    b, _ = provider({}, client=second)
    a.shutdown()
    b.shutdown()

    assert [c[0] for c in _contents(first.retains + second.retains)] == ["User: left over"]
    assert not list((hermes_env / "hindsight" / "unsent-retains").iterdir())

def test_auto_retain_is_persisted_before_the_first_network_attempt(provider, hermes_env):
    import os
    import stat

    outbox = hermes_env / "hindsight" / "unsent-retains"

    class InspectingClient(FlakyClient):
        async def aretain_batch(self, **kwargs):
            files = list(outbox.glob("*.json*"))
            assert files, "retain must be durable before network I/O"
            if os.name == "posix":
                assert stat.S_IMODE(files[0].stat().st_mode) == 0o600
            return await super().aretain_batch(**kwargs)

    client = InspectingClient()
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance._retain_every_n_turns = 1
    instance.sync_turn("write-ahead", "must survive a hard kill")
    instance._retain_queue.join()
    instance.shutdown()

    assert client.document_reads
    if os.name == "posix":
        assert stat.S_IMODE(outbox.stat().st_mode) == 0o700
    assert not list(outbox.glob("*.json*"))

def test_exhausted_retain_replays_after_restart_with_same_operation_id(provider, hermes_env, monkeypatch):
    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_RETAIN_MAX_ATTEMPTS", 1)
    first_client = FlakyClient(failures=1)
    first, _ = provider({"prefetch_waits_for_retain": False}, client=first_client)
    first._retain_every_n_turns = 1
    first.sync_turn("recover me", "same operation id")
    first._retain_queue.join()
    outbox = hermes_env / "hindsight" / "unsent-retains"
    files = list(outbox.glob("*.json"))
    assert files, "exhaustion must preserve the original payload"
    record = json.loads(files[0].read_text(encoding="utf-8"))
    retained = record["retain"]
    bank_id = next(iter(retained["operation_ids"]))
    operation_id = retained["operation_ids"][bank_id]
    retained["next_attempt_at"] = 0
    record["retain"] = retained
    files[0].write_text(json.dumps(record), encoding="utf-8")
    first.shutdown()

    replay_client = FlakyClient()
    replay, _ = provider({"prefetch_waits_for_retain": False}, client=replay_client)
    replay._retain_queue.join()
    assert replay_client.attempts[0]["operation_id"] == operation_id
    assert replay_client.document_reads
    assert not list(outbox.glob("*.json*"))
    replay.shutdown()

def test_completed_async_retain_stays_in_outbox_until_document_readback(provider, hermes_env):
    client = FlakyClient()
    client.document_available = False
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("delayed document", "readback later")
    instance._retain_queue.join()

    outbox = hermes_env / "hindsight" / "unsent-retains"
    assert list(outbox.glob("*.json*"))
    instance._settle_retain_ops()
    assert list(outbox.glob("*.json*")), "completed operation without document readback must remain durable"

    client.document_available = True
    instance._settle_retain_ops()
    assert not list(outbox.glob("*.json*"))
    instance.shutdown()


def test_permanent_retain_failure_is_dead_lettered_and_not_replayed(provider, hermes_env):
    client = FlakyClient(failures=1, error=ApiException(status=422, reason="Unprocessable"))
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    instance.sync_turn("invalid retain", "must remain inspectable")
    instance._retain_queue.join()
    instance.shutdown()

    dead_letters = list((hermes_env / "hindsight" / "unsent-retains" / "dead-letter").glob("*.json"))
    assert len(dead_letters) == 1
    assert "invalid retain" in dead_letters[0].read_text(encoding="utf-8")

    replay_client = FlakyClient()
    replay, _ = provider({"prefetch_waits_for_retain": False}, client=replay_client)
    replay._retain_queue.join()
    assert replay_client.attempts == []
    replay.shutdown()

def test_enqueue_writes_durable_outbox_before_network_io(provider, hermes_env):
    outbox = hermes_env / "hindsight" / "unsent-retains"

    class InspectingClient(FlakyClient):
        async def aretain_batch(self, **kwargs):
            assert list(outbox.glob("*.json*")), "write-ahead outbox must exist before network I/O"
            return await super().aretain_batch(**kwargs)

    client = InspectingClient()
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    turn = json.dumps([{"role": "user", "content": "write-ahead"}, {"role": "assistant", "content": "persist first"}])
    retain = instance._make_turn_retain_job(
        [turn], document_id="write-ahead-session", update_mode="append", label="retain"
    )
    instance._enqueue_retain(retain)
    instance._retain_queue.join()

    assert len(client.attempts) == 1
    instance.shutdown()

def test_stale_claim_is_recovered_after_a_hard_kill(provider, hermes_env):
    import os
    import time

    first, _ = provider({"prefetch_waits_for_retain": False}, client=FlakyClient())
    turn = json.dumps([{"role": "user", "content": "recover after hard kill"}])
    retain = first._make_turn_retain_job(
        [turn], document_id="hard-kill-session", update_mode="append", label="retain"
    )
    first._persist_retain_outbox(retain)
    outbox_id = first._retain_outbox_id(retain)
    original = first._outbox_paths[outbox_id]
    claimed = original.with_name(f"{original.name}.claimed-999999-deadbeef")
    original.rename(claimed)
    stale = time.time() - 301
    os.utime(claimed, (stale, stale))

    replay_client = FlakyClient()
    replay, _ = provider({"prefetch_waits_for_retain": False}, client=replay_client)
    replay._retain_queue.join()

    assert replay_client.attempts
    assert replay_client.attempts[0]["operation_id"] == retain.operation_ids[retain.bank_ids[0]]
    assert replay_client.document_reads
    assert not list((hermes_env / "hindsight" / "unsent-retains").glob("*.json*"))
    replay.shutdown()

def test_sync_retain_without_readback_is_preserved_for_manual_review_not_replayed(provider, hermes_env):
    client = FlakyClient()
    client.document_available = False
    instance, _ = provider({"retain_async": False, "prefetch_waits_for_retain": False}, client=client)
    instance._retain_every_n_turns = 1
    instance.sync_turn("ambiguous sync write", "must not duplicate")
    instance._retain_queue.join()
    instance.shutdown()

    dead_letters = list((hermes_env / "hindsight" / "unsent-retains" / "dead-letter").glob("*.json"))
    assert len(dead_letters) == 1
    assert "automatic replay disabled" in dead_letters[0].read_text(encoding="utf-8")
    assert len(client.attempts) == 1

    replay_client = FlakyClient()
    replay, _ = provider({"retain_async": False}, client=replay_client)
    replay._retain_queue.join()
    assert replay_client.attempts == []
    replay.shutdown()

def test_a_live_claim_is_not_stolen_after_the_lease_age(provider, hermes_env):
    import os
    import time

    first, _ = provider({"prefetch_waits_for_retain": False}, client=FlakyClient())
    turn = json.dumps([{"role": "user", "content": "still processing"}])
    retain = first._make_turn_retain_job(
        [turn], document_id="long-operation", update_mode="append", label="retain"
    )
    original = first._persist_retain_outbox(retain)
    claimed = original.with_name(f"{original.name}.claimed-{os.getpid()}-liveclaim")
    original.rename(claimed)
    stale = time.time() - 301
    os.utime(claimed, (stale, stale))

    replay_client = FlakyClient()
    replay, _ = provider({"prefetch_waits_for_retain": False}, client=replay_client)
    replay._retain_queue.join()

    assert replay_client.attempts == []
    assert claimed.exists(), "a live process still owns this claim"
    first.shutdown()
    replay.shutdown()

def test_exhausted_server_retry_budget_survives_restart(provider, hermes_env, monkeypatch):
    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_SERVER_RETRY_LIMIT", 1)
    first, _ = provider({"prefetch_waits_for_retain": False}, client=FlakyClient())
    turn = json.dumps([{"role": "user", "content": "server retry budget"}])
    retain = first._make_turn_retain_job(
        [turn], document_id="retry-budget", update_mode="append", label="retain"
    )
    retain.retain_async = True
    retain.server_retries[retain.bank_ids[0]] = 1
    first._persist_retain_outbox(retain)
    first.shutdown()

    replay_client = FlakyClient(op_status="failed")
    replay, _ = provider({"prefetch_waits_for_retain": False}, client=replay_client)
    replay._retain_queue.join()

    dead_letters = list((hermes_env / "hindsight" / "unsent-retains" / "dead-letter").glob("*.json"))
    assert len(dead_letters) == 1
    assert replay_client.attempts
    assert replay_client.retried == [], "a persisted exhausted retry budget must not reset on replay"
    replay.shutdown()

def test_fully_confirmed_outbox_entry_is_removed_after_crash(provider, hermes_env):
    first, _ = provider({"prefetch_waits_for_retain": False}, client=FlakyClient())
    turn = json.dumps([{"role": "user", "content": "already confirmed"}])
    retain = first._make_turn_retain_job(
        [turn], document_id="confirmed-before-crash", update_mode="append", label="retain"
    )
    retain.confirmed_banks = list(retain.bank_ids)
    path = first._persist_retain_outbox(retain)
    first.shutdown()

    replay_client = FlakyClient()
    replay, _ = provider({"prefetch_waits_for_retain": False}, client=replay_client)
    assert not path.exists()
    assert replay_client.attempts == []
    replay.shutdown()


def test_extra_bank_cooldown_replays_unconfirmed_bank_without_process_restart(provider, hermes_env, monkeypatch):
    import time

    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_EXTRA_BANK_COOLDOWN", 0.01)

    class MirrorFlakyClient(FlakyClient):
        def __init__(self):
            super().__init__()
            self.mirror_failures = 1

        async def aretain_batch(self, **kwargs):
            if kwargs["bank_id"] == "mirror" and self.mirror_failures:
                self.mirror_failures -= 1
                self.attempts.append(kwargs)
                raise ConnectionError("mirror unavailable")
            return await super().aretain_batch(**kwargs)

    client = MirrorFlakyClient()
    instance, _ = provider(
        {"additional_banks": ["mirror"], "prefetch_waits_for_retain": False},
        client=client,
    )
    instance._retain_every_n_turns = 1
    instance.sync_turn("mirror outage", "must recover")
    instance._retain_queue.join()

    outbox = hermes_env / "hindsight" / "unsent-retains"
    files = list(outbox.glob("*.json"))
    assert len(files) == 1
    record = json.loads(files[0].read_text(encoding="utf-8"))
    assert "mirror" not in record["retain"]["confirmed_banks"]
    assert record["retain"]["next_attempt_at"] is not None

    time.sleep(0.02)
    instance._resend_unsent_retains()
    instance._retain_queue.join()
    instance.shutdown()

    assert any(call["bank_id"] == "mirror" for call in client.retains)
    assert not list(outbox.glob("*.json*"))

def test_a_complete_temp_outbox_record_is_recovered_after_crash(provider, hermes_env):
    import os
    import time
    import uuid

    client = FlakyClient()
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    turn = json.dumps(
        [
            {"role": "user", "content": "recover temp write"},
            {"role": "assistant", "content": "before rename"},
        ]
    )
    retain = instance._make_turn_retain_job(
        [turn], document_id="temp-write-session", update_mode="append", label="retain"
    )
    folder = hermes_env / "hindsight" / "unsent-retains"
    folder.mkdir(parents=True, exist_ok=True)
    target_name = f"{time.time_ns()}-{uuid.uuid4().hex[:12]}.json"
    tmp = folder / f".{target_name}.{uuid.uuid4().hex}.tmp"
    tmp.write_text(json.dumps({"version": 1, "retain": retain.model_dump()}), encoding="utf-8")

    instance._resend_unsent_retains()
    assert client.attempts == [], "a live temp write must not be stolen by another provider"
    stale = time.time() - 301
    import os
    os.utime(tmp, (stale, stale))

    instance._resend_unsent_retains()
    instance._retain_queue.join()

    assert client.attempts
    assert client.attempts[0]["operation_id"] == retain.operation_ids[retain.bank_ids[0]]
    assert not list(folder.glob("*.json*"))
    instance.shutdown()

def test_a_corrupt_stale_temp_outbox_record_is_quarantined(provider, hermes_env):
    import os
    import time
    import uuid

    client = FlakyClient()
    instance, _ = provider({"prefetch_waits_for_retain": False}, client=client)
    folder = hermes_env / "hindsight" / "unsent-retains"
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / f".corrupt-{uuid.uuid4().hex}.json.{uuid.uuid4().hex}.tmp"
    tmp.write_text("{incomplete", encoding="utf-8")
    stale = time.time() - 301
    os.utime(tmp, (stale, stale))

    instance._resend_unsent_retains()

    quarantined = list((folder / "dead-letter").glob("*.corrupt"))
    assert not tmp.exists()
    assert len(quarantined) == 1
    assert client.attempts == []
    instance.shutdown()


def test_primary_append_fallback_keeps_mirror_append_payload_for_replay(provider, hermes_env, monkeypatch):
    """A primary bank's append fallback must not strip update_mode from an extra bank."""
    import time

    import hindsight_hermes as plugin

    monkeypatch.setattr(plugin, "_EXTRA_BANK_COOLDOWN", 0.01)
    refused = ApiException(status=400, reason="Bad Request")
    refused.body = json.dumps(
        {"detail": "update_mode='append' is not supported when document text storage (store_document_text) is disabled"}
    )

    class PrimaryFallbackMirrorFlakyClient(FlakyClient):
        def __init__(self):
            super().__init__()
            self.mirror_failures = 1

        async def aretain_batch(self, **kwargs):
            bank_id = kwargs["bank_id"]
            update_mode = kwargs["items"][0].get("update_mode")
            if bank_id == "primary" and update_mode == "append":
                self.attempts.append(kwargs)
                raise refused
            if bank_id == "mirror" and self.mirror_failures:
                self.mirror_failures -= 1
                self.attempts.append(kwargs)
                raise ConnectionError("mirror unavailable")
            return await super().aretain_batch(**kwargs)

    client = PrimaryFallbackMirrorFlakyClient()
    instance, _ = provider(
        {
            "bank_id": "primary",
            "additional_banks": ["mirror"],
            "retain_async": False,
            "prefetch_waits_for_retain": False,
        },
        client=client,
    )
    instance._retain_every_n_turns = 1
    instance.sync_turn("multi-bank replay", "preserve append mode per bank")
    instance._retain_queue.join()

    outbox = hermes_env / "hindsight" / "unsent-retains"
    files = list(outbox.glob("*.json"))
    assert len(files) == 1
    record = json.loads(files[0].read_text(encoding="utf-8"))["retain"]
    assert record["item"]["update_mode"] == "append"
    assert "update_mode" not in record["bank_items"]["primary"]
    assert record["resolved_document_ids"]["primary"] == record["own_document_id"]

    mirror_attempts = [call for call in client.attempts if call["bank_id"] == "mirror"]
    assert len(mirror_attempts) == 1
    assert mirror_attempts[0]["items"][0]["update_mode"] == "append"

    time.sleep(0.02)
    instance._resend_unsent_retains()
    instance._retain_queue.join()
    instance.shutdown()

    mirror_attempts = [call for call in client.attempts if call["bank_id"] == "mirror"]
    assert len(mirror_attempts) == 2
    assert all(call["items"][0]["update_mode"] == "append" for call in mirror_attempts)
    assert not list(outbox.glob("*.json"))
