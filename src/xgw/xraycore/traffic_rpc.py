"""Optional read-only traffic RPC on the applied Xray Unix socket."""

from __future__ import annotations

import json
import stat
import time
from pathlib import Path

from ..paths import Paths
from . import metrics
from .api import config_listen, server_address

_RPC_TIMEOUT = 0.25
_RETRY_SECONDS = 5.0
_SERVICE = "xray.app.stats.command"


def _message_types():
    # Wire fields from Xray's app/stats/command/command.proto at v26.11.9.
    from google.protobuf import descriptor_pb2, descriptor_pool, message_factory

    spec = descriptor_pb2.FileDescriptorProto(name="xgw_xray_traffic.proto",
                                             package=_SERVICE, syntax="proto3")
    field = descriptor_pb2.FieldDescriptorProto
    request = spec.message_type.add(name="QueryStatsRequest")
    request.field.add(name="pattern", number=1, type=field.TYPE_STRING)
    request.field.add(name="reset", number=2, type=field.TYPE_BOOL)
    counter = spec.message_type.add(name="Stat")
    counter.field.add(name="name", number=1, type=field.TYPE_STRING)
    counter.field.add(name="value", number=2, type=field.TYPE_INT64)
    reply = spec.message_type.add(name="QueryStatsResponse")
    reply.field.add(name="stat", number=1, label=field.LABEL_REPEATED, type=field.TYPE_MESSAGE,
                    type_name=f".{_SERVICE}.Stat")
    descriptor = descriptor_pool.DescriptorPool().Add(spec)
    return (message_factory.GetMessageClass(descriptor.message_types_by_name["QueryStatsRequest"]),
            message_factory.GetMessageClass(descriptor.message_types_by_name["QueryStatsResponse"]))


class _StatsClient:
    def __init__(self, endpoint: Path) -> None:
        import grpc

        self._request, reply = _message_types()
        self._rpc_error = grpc.RpcError
        self._channel = grpc.insecure_channel(
            server_address(str(endpoint)),
            options=(("grpc.enable_retries", 0), ("grpc.enable_http_proxy", 0),
                     ("grpc.max_receive_message_length", 16 * 1024)),
        )
        self._query = self._channel.unary_unary(
            f"/{_SERVICE}.StatsService/QueryStats",
            request_serializer=self._request.SerializeToString,
            response_deserializer=reply.FromString,
        )

    def read(self, tag: str) -> dict[str, int]:
        prefix = f"outbound>>>{tag}>>>traffic>>>"
        try:
            response = self._query(self._request(pattern=prefix, reset=False), timeout=_RPC_TIMEOUT)
        except self._rpc_error as exc:
            raise OSError("чтение счётчиков Xray через gRPC недоступно") from exc
        result: dict[str, int] = {}
        for row in response.stat:
            direction = row.name.removeprefix(prefix)
            if (not row.name.startswith(prefix) or direction not in ("uplink", "downlink")
                    or direction in result or metrics.byte_counter(row.value) is None):
                raise ValueError("некорректный счётчик Xray в ответе gRPC")
            result[direction] = row.value
        return result

    def close(self) -> None:
        self._channel.close()


class FreshTraffic:
    """Reuse a channel while the confirmed configuration and Unix endpoint are unchanged."""

    def __init__(self, paths: Paths, *, clock=time.monotonic) -> None:
        self._paths = paths
        self._clock = clock
        self._client: _StatsClient | None = None
        self._stamp: tuple[int, ...] | None = None
        self._compatible = False
        self._retry_after = 0.0

    def _active_stamp(self) -> tuple[int, ...]:
        config = self._paths.xray_config_file.stat()
        endpoint = self._paths.xray_api_socket.lstat()
        if not stat.S_ISSOCK(endpoint.st_mode):
            raise OSError("Xray API должен использовать локальный Unix-сокет")
        return (config.st_dev, config.st_ino, config.st_mtime_ns, config.st_size,
                endpoint.st_dev, endpoint.st_ino, endpoint.st_ctime_ns)

    def _drop_channel(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def close(self) -> None:
        self._drop_channel()
        self._stamp = None
        self._compatible = False

    def read(self, tag: str) -> dict:
        if self._paths.api_dirty_file.exists():
            self.close()
            raise RuntimeError("применение конфигурации Xray не подтверждено")
        if tag.startswith("proxy-") and ">>>" not in tag:
            try:
                current = self._active_stamp()
                if current != self._stamp:
                    self.close()
                    applied = json.loads(self._paths.xray_config_file.read_text(encoding="utf-8"))
                    self._compatible = config_listen(applied) == str(self._paths.xray_api_socket)
                    self._stamp = current
                    self._retry_after = 0.0
                if self._compatible and self._clock() >= self._retry_after:
                    if self._client is None:
                        self._client = _StatsClient(self._paths.xray_api_socket)
                    counts = self._client.read(tag)
                    if not self._paths.api_dirty_file.exists() and self._active_stamp() == current:
                        return {"stats": {"outbound": {tag: counts}}}
                    self.close()
            except (ImportError, OSError, RuntimeError, ValueError):
                self._drop_channel()
                self._retry_after = self._clock() + _RETRY_SECONDS
        return metrics.fetch_applied(self._paths)
