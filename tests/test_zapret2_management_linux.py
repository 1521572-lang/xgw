"""ThinkCentre-only check: independent processes contend on the actual flock."""

import multiprocessing

from xgw import config, managed
from xgw.desync import schema
from xgw.watch.zapret2_management import command


def _writer(cfg, expected, value, start, connection):
    with connection:
        start.wait(timeout=30)
        body = {"expected": expected, "settings": {"retry_seconds": value}}
        result = command(cfg, "settings", body, ready=True, capture={"mode": "on"})
        connection.send((result["code"], result.get("config_key")))


def test_processes_compare_revision_inside_file_lock(tmp_path):
    cfg = tmp_path / "config.toml"
    cfg.write_text("", encoding="utf-8")
    expected = schema.fingerprint(config.load(cfg)[0].desync)
    # The full suite can have live threads. Start fresh interpreters and let
    # both finish importing the module before they race on the same revision.
    context = multiprocessing.get_context("spawn")
    values = (120, 180)
    start = context.Barrier(len(values))
    readers, workers = {}, []
    try:
        for value in values:
            reader, writer = context.Pipe(duplex=False)
            readers[value] = reader
            with writer:
                args = (cfg, expected, value, start, writer)
                process = context.Process(target=_writer, args=args)
                process.start()
                workers.append(process)
        results = {}
        for value, reader in readers.items():
            assert reader.poll(60), f"writer {value} timed out"
            results[value] = reader.recv()
        for process in workers:
            process.join(timeout=5)
            assert process.exitcode == 0
        actual = config.load(cfg)[0]
        revision = schema.fingerprint(actual.desync)
        assert revision != expected
        assert set(results.values()) == {("conflict", revision), ("saved", revision)}
        assert results.get(actual.zapret2.retry_seconds) == ("saved", revision)
        assert managed.path_for(cfg).stat().st_mode & 0o777 == 0o600
    finally:
        for reader in readers.values():
            reader.close()
        for process in workers:
            if process.is_alive():
                process.terminate()
                process.join(timeout=5)
            if process.is_alive():
                process.kill()
                process.join(timeout=5)
            process.close()
