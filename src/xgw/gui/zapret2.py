"""Управление дополнительным путём zapret2 через API панели."""

from __future__ import annotations

import time
from datetime import UTC, datetime

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from . import model
from .operations import Control, Page, Rows, plain
from .pages import _scroll
from .widgets import set_text, tone

MODES = {"off": "Выключен", "compare": "Сравнение с VPN", "standalone": "Весь шлюз без VPN"}
JOB_STATES = {"idle": "Проверка не запускалась", "queued": "Ожидает запуска",
              "running": "Проверка идёт", "restoring": "Возвращаются настройки",
              "complete": "Проверка завершена", "cancelled": "Проверка отменена",
              "interrupted": "Прервана перезапуском", "conflict": "Настройки изменены извне",
              "failed": "Ошибка проверки", "restore_failed": "Возврат не подтверждён",
              "unavailable": "Состояние недоступно"}

REQUIREMENTS = ("HTTPS-проверка YouTube "
                "принимает страницу /t/terms и CDN /videoplayback или экспериментальный "
                "/generate_204. Она подтверждает доступность соединения. Для обычной "
                "проверки файла нужны HTTP 2xx и 16 КиБ тела. Перенаправления не выполняются.")


def selective_action(view: dict) -> tuple[str, str]:
    youtube = view.get("youtube_scope") is True
    label = ("YouTube" if youtube else "Домены") + " через zapret2 + VPN"
    scope = "сайт и видео YouTube" if youtube else "выбранные HTTPS-домены"
    text = (f"После успешной проверки {scope} пойдут через zapret2 с домашнего IP. "
            "Остальной трафик по умолчанию идёт через VPN-серверы подписок. "
            "Исключения, правила устройств и пула сохраняются. "
            "При сбое zapret2 новые соединения вернутся на VPN.")
    if view.get("mode") == "standalone" or view.get("gateway_route") == "vpn_restoring":
        text = ("Для возврата к VPN нужен настроенный сервер. Дождитесь подтверждения "
                "маршрута в главном окне. " + text)
    return label, text


def expiry_text(view: dict) -> str:
    lines = []
    for item in view.get("probe_expiry", []):
        until = item.get("expires_at")
        if until is None:
            detail = "срок по адресу неизвестен"
        else:
            stamp = datetime.fromtimestamp(until, UTC).strftime("%d.%m.%Y %H:%M UTC")
            detail = ("срок expire истёк " if until <= time.time() else "expire до ") + stamp
        lines.append(f"Проверка {item['probe']} · {detail}")
    return "\n".join(lines)


def summary(state: dict | None, stale: bool) -> tuple[str, str]:
    view = (state or {}).get("zapret2") or {}
    if not view:
        return "off", "zapret2 · нужны данные новой панели"
    if stale or view.get("fresh") is False:
        return "warn", "zapret2 · данные устарели"
    kind = {"active": "ok", "blocked": "bad", "fallback": "warn", "error": "bad",
            "absent": "warn",
            "pending": "busy", "preparing": "busy", "unknown": "warn"}.get(view["state"], "off")
    return kind, "zapret2 · " + view["title"]


class SettingsDialog(QDialog):
    def __init__(self, parent, view: dict) -> None:
        super().__init__(parent)
        self.setWindowTitle("Настройки zapret2")
        self.resize(580, 560)
        self.can_replace_cdn = view.get("can_replace_cdn_probe") is True
        outer = QVBoxLayout(self)
        content = QWidget()
        box = QVBoxLayout(content)
        box.addWidget(plain("Выбранные домены открываются через домашний IP. "
                            "Для YouTube нужны вместе страница и видеосеть."))
        box.addWidget(plain(REQUIREMENTS))
        box.addWidget(plain(expiry_text(view)))
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self.domains = QPlainTextEdit("\n".join(view.get("domains", [])))
        self.domains.setMaximumHeight(110)
        self.domains.setAccessibleName("Домены zapret2, по одному на строку")
        form.addRow("Домены", self.domains)
        box.addWidget(plain("Формат доменов — domain:имя или full:имя, по одному на строку."))
        self.strategy = QComboBox()
        self.strategy.addItems(view.get("strategies") or ["multisplit", "multidisorder"])
        selected = (view.get("selected_strategy") or view.get("configured_strategy")
                    or "multisplit")
        if self.strategy.findText(selected) < 0:
            self.strategy.addItem(selected)  # Never silently replace a dormant preference.
        self.strategy.setCurrentText(selected)
        form.addRow("Стратегия", self.strategy)
        self.strategy.setToolTip("Flowseal ALT9 работает только в режиме «Весь шлюз без VPN». "
                                 "Для работы с VPN выберите другую стратегию.")
        self.flowseal_exclusions = None
        self.saved_flowseal_exclusions = view.get("flowseal_exclude_domains")
        if isinstance(self.saved_flowseal_exclusions, list) and (
            selected == "flowseal_alt9" or self.saved_flowseal_exclusions
        ):
            self.flowseal_exclusions = QPlainTextEdit("\n".join(self.saved_flowseal_exclusions))
            self.flowseal_exclusions.setMaximumHeight(72)
            self.flowseal_exclusions.setAccessibleName("Исключения ALT9, по одному имени на строку")
            self.flowseal_exclusions.setReadOnly(
                view.get("can_edit_flowseal_exclusions") is not True,
            )
            self.flowseal_exclusions.setToolTip(
                "Имена и поддомены. Для правки выключите выбранный режим.",
            )
            label = ("Исключения ALT9 (только чтение)" if self.flowseal_exclusions.isReadOnly()
                     else "Исключения ALT9")
            form.addRow(label, self.flowseal_exclusions)
        self.transport = QCheckBox("HTTPS-проверка YouTube и CDN")
        self.transport.setChecked(view.get("youtube_transport_probe") is True)
        form.addRow(self.transport)
        presets = view.get("youtube_domains") or []
        self.use_youtube = QPushButton("Заменить список на домены YouTube", content)
        self.use_youtube.setAutoDefault(False)
        self.use_youtube.setToolTip("Изменить список в форме. Для применения нажмите «Сохранить».")
        self.use_youtube.clicked.connect(lambda: self.domains.setPlainText("\n".join(presets)))
        self.use_youtube.setVisible(bool(presets) and self.transport.isChecked())
        self.transport.toggled.connect(lambda on: self.use_youtube.setVisible(on and bool(presets)))
        form.addRow(self.use_youtube)
        self.urls = []
        for title in ("HTTPS-страница", "HTTPS-адрес CDN"):
            field = QLineEdit()
            field.setEchoMode(QLineEdit.EchoMode.Password)
            field.setAccessibleName(title)
            self.urls.append(field)
            form.addRow(title, field)
        self.use_page = QPushButton("Подставить страницу условий YouTube", content)
        self.use_page.setAutoDefault(False)
        self.use_page.clicked.connect(self.fill_page)
        self.use_page.setVisible(self.transport.isChecked())
        self.transport.toggled.connect(self.use_page.setVisible)
        form.addRow(self.use_page)
        box.addLayout(form)
        replacement = ("При включённой HTTPS-проверке можно заменить только адрес CDN."
                       if self.can_replace_cdn else "Для сохранения проб заполните оба адреса.")
        box.addWidget(plain(f"Сохранено адресов проверок — {view.get('probe_count', 0)}. "
                            "Пустые поля сохраняют прежние адреса. " + replacement))
        if view.get("youtube_transport_probe"):
            box.addWidget(plain("Включена HTTPS-проверка YouTube и CDN. Она проверяет "
                                "доступность транспорта, а не воспроизведение ролика."))
        self.clear_urls = QCheckBox("Удалить сохранённые адреса проверок")
        self.clear_urls.toggled.connect(self.use_page.setDisabled)
        self.clear_urls.toggled.connect(
            lambda checked: [f.setEnabled(not checked) for f in self.urls])
        box.addWidget(self.clear_urls)
        outer.addWidget(_scroll(content))
        self.error = plain(name="muted")
        outer.addWidget(self.error)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Сохранить")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)

    def fill_page(self) -> None:
        self.urls[0].setText("https://www.youtube.com/t/terms")
        self.urls[1].setFocus()

    def values(self) -> dict:
        result = {"domains": [s.strip().lower() for s in self.domains.toPlainText().splitlines()
                              if s.strip()], "strategy": self.strategy.currentText(),
                  "youtube_transport_probe": self.transport.isChecked()}
        if self.flowseal_exclusions is not None and not self.flowseal_exclusions.isReadOnly():
            exclusions = [
                s.strip().lower()
                for s in self.flowseal_exclusions.toPlainText().splitlines()
                if s.strip()
            ]
            if exclusions != self.saved_flowseal_exclusions:
                result["flowseal_exclude_domains"] = exclusions
        urls = [field.text().strip() for field in self.urls]
        if self.clear_urls.isChecked():
            result["probe_urls"] = []
        elif self.can_replace_cdn and self.transport.isChecked() and not urls[0] and urls[1]:
            result["cdn_probe_url"] = urls[1]
        elif any(urls):
            result["probe_urls"] = urls
        return result

    def accept(self) -> None:
        urls = self.values().get("probe_urls")
        if urls and not all(urls):
            set_text(self.error, "Заполните оба адреса или оставьте оба поля пустыми.")
            return
        super().accept()


class Zapret2Page(Page):
    def __init__(self, main) -> None:
        super().__init__(main, "zapret2")
        box, self.status_note, self.status = self.card("Маршрутизация")
        self.mode_note = plain(name="muted")
        box.addWidget(self.mode_note)
        self.more = QPushButton("Дополнительные режимы")
        self.more.setCheckable(True)
        self.more.setToolTip("Работа всего шлюза без VPN, Flowseal ALT9 и сравнение с VPN.")
        self.advanced = Rows()
        self.advanced.hide()
        self.more.toggled.connect(self.advanced.setVisible)
        box.addWidget(self.more)
        box.addWidget(self.advanced)
        _, note, self.settings_rows = self.card("Настройки")
        note.hide()
        _, self.results_note, self.results = self.card("Последние проверки")
        _, self.jobs_note, self.jobs_rows = self.card("Проверка стратегий")
        self.body.addStretch(1)

    def view(self) -> dict:
        return (self.main.state or {}).get("zapret2") or {}

    def mode_control(self, text: str, mode: str, question: str) -> Control:
        view = self.view()

        def mode_available(current: dict) -> bool:
            if (current.get("job") or {}).get("state") in ("queued", "running", "restoring"):
                return False
            if mode == "off":
                return (current.get("can_off", False)
                        and current.get("gateway_route") != "vpn_restoring")
            return (
                not model.standalone_route(self.main.state, self.main.stale)
                and mode in current.get("blockers", {})
                and not current["blockers"][mode]
            )

        key = view.get("config_key")
        return self.control(
            text, "zapret2/mode", {"mode": mode, "expected": key}, key="zapret2",
            question=question, tooltip=question, enabled=mode_available(view),
            primary=mode == "selective",
            still_valid=lambda: (
                self.view().get("config_key") == key and mode_available(self.view())
            ),
        )

    def edit(self) -> None:
        view = self.view()
        if (not self.can_act("zapret2") or not view.get("can_edit")
                or model.standalone_route(self.main.state, self.main.stale)):
            return
        dialog = SettingsDialog(self, view)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        if (self.can_act("zapret2") and self.view().get("can_edit")
                and not model.standalone_route(self.main.state, self.main.stale)
                and self.view().get("config_key") == view.get("config_key")):
            self.main.client.act("zapret2/settings", {
                "expected": view["config_key"], "settings": dialog.values(),
            }, key="zapret2")

    def show_advanced(self, view: dict, running: bool) -> None:
        blockers = view.get("blockers", {})
        self.advanced.update_rows([
            ("standalone", MODES["standalone"], "\n".join(blockers.get("standalone", [])), (
                self.mode_control("Весь шлюз без VPN", "standalone",
                                  "Переключить весь шлюз на прямой интернет без VPN? "
                                  "Выбранные HTTPS-домены пойдут через zapret2, остальные "
                                  "напрямую. VPN-соединения прервутся. Правила VPN для "
                                  "устройств и пула будут приостановлены. При сбое zapret2 "
                                  "выбранные домены блокируются, VPN автоматически не включается."),
                self.control("Подготовить Flowseal ALT9", "zapret2/import",
                             {"import": "flowseal_alt9", "expected": view.get("config_key")},
                             key="zapret2", enabled=view["mode"] == "off" and not running,
                             tooltip="Профиль только для режима «Весь шлюз без VPN».",
                             question="Проверить локальные файлы и сохранить профиль ALT9? "
                             "Он работает только в режиме «Весь шлюз без VPN»."),
            )),
            ("compare", MODES["compare"], "\n".join(blockers.get("compare", [])), (
                self.mode_control("Сравнить с VPN", "compare",
                                  "Выполнить один круг запросов к сохранённым адресам через VPN "
                                  "и напрямую через zapret2? Клиентский маршрут сохранится. "
                                  "Прямые запросы используют домашний IP."),
            )),
        ])

    def show_state(self, state: dict | None) -> None:
        self.show_hint(state)
        view = (state or {}).get("zapret2") or {}
        job = view.get("job") or {"state": "idle"}
        running = job["state"] in ("queued", "running", "restoring")
        kind, title = summary(state, self.main.stale)
        set_text(self.status_note, title)
        tone(self.status_note, kind)
        self.more.setVisible(bool(view))
        if not view:
            self.status.update_text([("Требуется обновление панели шлюза",
                                      "Установите код поддержки zapret2 в интерфейсе.")])
            self.more.setChecked(False)
            self.advanced.update_rows([])
            self.mode_note.hide()
            self.settings_rows.update_rows([])
            self.jobs_rows.update_rows([])
            self.results.update_rows([])
            return
        returning = model.standalone_route(state, self.main.stale) is not None
        self.settings_rows.setEnabled(not returning)
        off_question = ("Выйти из режима без VPN? Соединения могут прерваться. "
                        "Для возврата к VPN нужен настроенный сервер. Дождитесь подтверждения "
                        "маршрута в главном окне." if returning else
                        "Выключить обработку выбранных доменов? Если общий движок zapret2 "
                        "настроен на auto, он возобновит работу. Смена режима прервёт соединения.")
        selective, explanation = selective_action(view)
        controls = (
            self.mode_control(selective, "selective", explanation),
            self.mode_control("Запросить возврат к VPN" if returning else "Выключить zapret2",
                              "off", off_question),
        )
        detail = ("Последнее известное состояние. " if self.main.stale else "") + view["detail"]
        last_transport_ok = (view.get("evidence") or {}).get("last_transport_ok_at")
        if last_transport_ok and not self.main.stale:
            stamp = datetime.fromtimestamp(last_transport_ok, UTC).strftime("%d.%m %H:%M:%S UTC")
            detail += "\nПоследний успех HTTPS: " + stamp
        counters = view.get("counters") or {}
        overflow, netlink = counters.get("queue_overflow"), counters.get("queue_netlink_dropped")
        if (not self.main.stale and view.get("state") == "active"
                and view.get("fresh") is True and view.get("policy_matched") is True):
            pending = counters.get("queue_pending_packets")
            depth = str(pending) if type(pending) is int and pending >= 0 else "нет данных"
            detail += f"\nПакеты в очереди · {depth}"
            if all(type(value) is int and value >= 0 for value in (overflow, netlink)):
                detail += f"\nПотери очереди · переполнение {overflow} · доставка netlink {netlink}"
        mode_label = selective if view["mode"] == "selective" else MODES.get(view["mode"], "—")
        if view.get("gateway_route") == "vpn_restoring":
            mode_label = "Ожидается возврат к VPN"
        elif view.get("source") == "engine":
            mode_label = ("Движок zapret2" if view.get("engine_mode") == "auto"
                          else "Обработка выключена")
        self.status.update_rows([("mode", "Выбран режим — " + mode_label,
                                  detail, controls)])
        self.show_advanced(view, running)
        reasons = view.get("blockers", {}).get("selective", [])
        set_text(self.mode_note, f"Режим «{selective}» недоступен. " + " ".join(reasons)
                 if reasons else "")
        self.mode_note.setVisible(bool(reasons))
        strategy = view.get("strategy") or view.get("configured_strategy") or "не подтверждена"
        strategy_label = "Стратегия" if view.get("strategy") else "Настроенная стратегия"
        settings = (f"{strategy_label} {strategy} · адресов проверок {view['probe_count']}\n"
                    f"Проверка каждые {view['check_seconds']} с · повтор после отказа "
                    f"через {view['retry_seconds']} с · бюджет {view['daily_probe_mb']} МиБ/сутки\n"
                    + "\n".join(view["domains"]))
        budget = view.get("probe_budget")
        if budget and not self.main.stale:
            remaining = budget["remaining_bytes"] / (1024 * 1024)
            settings += f"\nОстаток бюджета проб: {remaining:.2f} МиБ · сброс в 00:00 UTC"
        settings += "\n" + REQUIREMENTS + "\n" + expiry_text(view)
        self.settings_rows.update_rows([("settings", "Домены и проверки", settings, (
            Control("Настроить", self.edit,
                    view.get("can_edit", False) and self.can_act("zapret2") and not running),
            self.control("CDN-проба без подписи", "zapret2/probe",
                         {"probe": "persistent", "expected": view.get("config_key")},
                         key="zapret2", enabled=view["mode"] == "off" and not running,
                         question="Сохранить служебный HTTPS-адрес того же CDN без подписи? "
                         "Работу видео нужно проверить отдельно."),
        ))])
        controls = [
            self.control("Проверить девять стратегий", "zapret2/job/start", {
                "expected": view.get("config_key"),
                "candidates": ["multisplit", "multidisorder", "fake_md5_split", "fake_seq",
                               "fake_seq_split", "fake_md5", "hostfakesplit_md5",
                               "fake_static_md5", "fake_clone_md5"],
                "rounds": 2, "budget_seconds": 3600,
            }, key="zapret2", enabled=not returning and not running and view["mode"] == "off",
                question="Запустить два круга HTTPS-проверок до 60 минут? "
                         "Задание временно меняет профиль и включает Selective, "
                         "затем возвращает исходные настройки."),
            self.control("Отменить и вернуть настройки", "zapret2/job/cancel",
                         {"id": job.get("id")}, key="zapret2", enabled=running),
        ]
        if not returning and job.get("restore") == "pass":
            controls.append(self.control(
                "Вернуть исходный профиль", "zapret2/job/reset",
                {"id": job["id"], "expected": view.get("config_key")}, key="zapret2",
                enabled=not running and view["mode"] == "off"))
            for profile in job.get("candidates", []):
                hits = [r for r in job.get("results", []) if r["candidate"] == profile]
                if len(hits) == 2 and all(r["transport"] == "https_reachable" for r in hits):
                    controls.append(self.control(
                        "Сохранить " + profile, "zapret2/job/pin",
                        {"id": job["id"], "expected": view.get("config_key"),
                         "candidate": profile}, key="zapret2",
                        enabled=not running and view["mode"] == "off"))
        text = "\n".join(f"{r['candidate']} · {r['transport']} · {r['reason']}"
                         for r in job.get("results", []))
        self.jobs_rows.update_rows([("job", JOB_STATES.get(job["state"], "Нет данных"),
                                    text, controls)])
        set_text(self.jobs_note, "HTTPS-пробы проверяют транспорт. Качество видео измеряет плеер.")
        rows = []
        for row in view.get("probes", []):
            verdict = ("не запускалась" if row.get("verdict") == "not_run" else
                       "успех" if row["ok"] else "не прошла")
            title = f"Проверка {row['probe']} · {row['path']} · {verdict}"
            code = (f"HTTP {row['http']}" if row["http"] else
                    f"CONNECT {row['connect_http']}" if row["connect_http"] else "Нет HTTP-ответа")
            detail = row.get("detail", "")
            if row.get("verdict") != "not_run":
                detail += f"\n{code} · байт {row['bytes']} · переходов {row['redirects']}"
            if row.get("checked_at"):
                checked = datetime.fromtimestamp(row["checked_at"], UTC)
                stamp = checked.strftime("%d.%m %H:%M:%S UTC")
                detail += "\nПроверено " + stamp
            rows.append((title, detail))
        self.results.update_text(rows)
        set_text(self.results_note, "HTTP-проверка не подтверждает воспроизведение видео. "
                 "Срок expire взят из адреса и не подтверждает его действительность." if rows
                 else "Результатов проверок пока нет.")
