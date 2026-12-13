from __future__ import annotations

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .controller import FreeGateController


class _FreeGateWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, operation, parent=None):
        super().__init__(parent)
        self.operation = operation

    def run(self):
        try:
            self.completed.emit(self.operation())
        except Exception as exc:
            self.failed.emit(str(exc))


class FreeGatePage(QWidget):
    """Bilingual Windows VPN Gate page (Mihomo/OpenVPN backend)."""

    log_line = Signal(str)

    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.controller = FreeGateController(
            main_window.engine.system_proxy,
            lambda message: self.log_line.emit(str(message)),
        )
        self.active = False
        self._busy = False
        self._worker: _FreeGateWorker | None = None
        self._build()
        self.log_line.connect(self._append_log)
        self.refresh_button.clicked.connect(self.refresh)
        self.connect_button.clicked.connect(self.connect)
        self.disconnect_button.clicked.connect(self.disconnect)
        self.country_combo.currentIndexChanged.connect(self._country_changed)
        self._set_state("idle", "Refresh to fetch the latest public VPN Gate volunteer pool.")
        self._update_controls()

    def _text(self, persian: str, english: str) -> str:
        return self.main_window._ui_text(persian, english)

    def _build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(26, 22, 26, 20)
        outer.setSpacing(14)

        header = self.main_window._page_header(
            "فری‌گیت / VPN Gate",
            "FreeGate / VPN Gate",
            "سرورهای داوطلب عمومی، رتبه‌بندی خودکار و اتصال OpenVPN",
            "Public volunteer servers, automatic ranking and OpenVPN connection",
        )
        outer.addWidget(header)

        card = QFrame()
        card.setObjectName("freegateCard")
        row = QHBoxLayout(card)
        row.setContentsMargins(16, 12, 16, 12)
        row.setSpacing(10)

        country_label = self.main_window._bind_text(QLabel(), "کشورها", "Countries")
        self.country_combo = QComboBox()
        for label, code in (
            ("Japan + Korea (JP,KR)", "JP,KR"),
            ("Japan (JP)", "JP"),
            ("Korea (KR)", "KR"),
            ("Sweden (SE)", "SE"),
            ("Thailand (TH)", "TH"),
            ("Russia (RU)", "RU"),
        ):
            self.country_combo.addItem(label, code)
        row.addWidget(country_label)
        row.addWidget(self.country_combo, 1)

        self.refresh_button = self.main_window._action_button(
            "به‌روزرسانی سرورها", "Refresh servers", "refresh", "secondaryAction"
        )
        self.connect_button = self.main_window._action_button(
            "اتصال", "Connect", "play", "primaryAction"
        )
        self.disconnect_button = self.main_window._action_button(
            "قطع اتصال", "Disconnect", "square", "secondaryAction"
        )
        row.addWidget(self.refresh_button)
        row.addWidget(self.connect_button)
        row.addWidget(self.disconnect_button)
        outer.addWidget(card)

        self.status_label = QLabel()
        self.status_label.setObjectName("freegateStatus")
        self.status_label.setWordWrap(True)
        outer.addWidget(self.status_label)

        self.table = QTableWidget(0, 3)
        self.table.setObjectName("freegateServers")
        self.table.setHorizontalHeaderLabels([
            self._text("سرور", "Server"),
            self._text("نشانی", "Host"),
            self._text("درگاه", "Port"),
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        outer.addWidget(self.table, 1)

        note = self.main_window._bind_text(
            QLabel(),
            "اتصال ویندوز از Mihomo و OpenVPN استفاده می‌کند. این موتور با SoftEther بومی اندروید متفاوت است؛ فقط پس از تأیید ترافیک واقعی، پراکسی ویندوز فعال می‌شود.",
            "Windows uses Mihomo and OpenVPN for this engine. It is separate from Android's native SoftEther client; the Windows proxy is enabled only after a real traffic check.",
        )
        note.setObjectName("freegateNote")
        note.setWordWrap(True)
        outer.addWidget(note)

    def _country_changed(self, _index: int) -> None:
        if not self.active:
            self._update_controls()

    def _selected_countries(self) -> str:
        value = self.country_combo.currentData()
        return str(value or "JP,KR")

    def _set_state(self, state: str, detail: str):
        labels = {
            "idle": ("آماده", "Ready"),
            "refreshing": ("در حال دریافت فهرست VPN Gate…", "Fetching VPN Gate list…"),
            "connecting": ("در حال اتصال و آزمایش ترافیک…", "Connecting and verifying traffic…"),
            "connected": ("متصل", "Connected"),
            "disconnecting": ("در حال قطع اتصال…", "Disconnecting…"),
            "error": ("خطا", "Error"),
        }
        fa, en = labels.get(state, labels["idle"])
        language = getattr(self.main_window, "language", "fa")
        title = fa if language == "fa" else en
        self.status_label.setText(f"{title} — {detail}")

    def _append_log(self, line: str) -> None:
        self.main_window.bridge.log.emit(f"[FreeGate] {line}")

    def _run(self, operation, done, busy_state: str, busy_detail: str):
        if self._busy:
            return
        self._busy = True
        self._update_controls()
        self._set_state(busy_state, busy_detail)
        worker = _FreeGateWorker(operation, self)
        self._worker = worker
        worker.completed.connect(done)
        worker.failed.connect(self._failed)
        worker.finished.connect(self._worker_finished)
        worker.start()

    def refresh(self):
        if self.active:
            return
        country = self._selected_countries()
        self._run(
            lambda: self.controller.refresh(country),
            self._refreshed,
            "refreshing",
            f"VPN Gate ({country})",
        )

    def _refreshed(self, result):
        summary = result.get("summary", {})
        pool = summary.get("pool", {})
        servers = result.get("servers", [])
        self.table.setRowCount(len(servers))
        for row, server in enumerate(servers):
            for col, key in enumerate(("name", "server", "port")):
                item = QTableWidgetItem(str(server.get(key, "")))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, col, item)
        self._set_state(
            "idle",
            f"{pool.get('total', len(servers))} nodes ready across "
            f"{summary.get('country', self._selected_countries())}. "
            "Auto-switch selects a healthy node.",
        )
        warnings = result.get("warnings", "")
        if warnings:
            self._append_log(warnings[-600:])

    def _stop_existing_engines_and_connect(self):
        """Stop all other VPN owners before FreeGate takes the proxy."""
        window = self.main_window
        window.engine.stop(notify=True)

        pow = window.pow_controller
        if pow.busy:
            pow.disconnect(quiet=True)
            deadline = __import__("time").monotonic() + 22
            while pow.busy and __import__("time").monotonic() < deadline:
                __import__("time").sleep(0.1)
            if pow.busy:
                raise RuntimeError("UAC PoW did not release its tunnel before FreeGate startup.")

        direct = window.direct_controller
        if direct.busy:
            direct.stop()
            if not direct.coordinator.wait(18):
                raise RuntimeError("Direct engine did not release its tunnel before FreeGate startup.")

        tor = window.tor_controller
        if tor.busy:
            tor.stop()
            if not tor.coordinator.wait(18):
                raise RuntimeError("Tor did not release its tunnel before FreeGate startup.")

        return self.controller.connect()

    def connect(self):
        if self.active:
            return
        self._run(
            self._stop_existing_engines_and_connect,
            self._connected,
            "connecting",
            "Stopping other engines, then verifying a VPN Gate route",
        )

    def _connected(self, result):
        self.active = True
        self.main_window.freegate_active = True
        self.main_window.engine_switch.setEnabled(False)
        self.main_window.connect_button.setEnabled(False)
        self.main_window._sync_engine_nav()
        self._set_state(
            "connected",
            f"Windows proxy is routed through 127.0.0.1:{result.get('port', 7890)}.",
        )

    def disconnect(self):
        if not self.active and not self.controller.active:
            return
        self._run(
            self.controller.disconnect,
            self._disconnected,
            "disconnecting",
            "Restoring the previous Windows proxy",
        )

    def _disconnected(self, _result):
        self.active = False
        self.main_window.freegate_active = False
        self.main_window.engine_switch.setEnabled(True)
        self.main_window.connect_button.setEnabled(True)
        self.main_window._sync_engine_nav()
        self._set_state("idle", "Disconnected. Your previous Windows proxy settings were restored.")

    def _failed(self, message: str):
        self._set_state("error", message)
        self._append_log(message)
        if not self.controller.active:
            self.active = False
            self.main_window.freegate_active = False
            self.main_window.engine_switch.setEnabled(True)
            self.main_window.connect_button.setEnabled(True)
            self.main_window._sync_engine_nav()

    def _worker_finished(self):
        self._busy = False
        self._worker = None
        self._update_controls()

    def _update_controls(self):
        self.refresh_button.setEnabled(not self._busy and not self.active)
        self.country_combo.setEnabled(not self._busy and not self.active)
        self.connect_button.setEnabled(not self._busy and not self.active)
        self.disconnect_button.setEnabled(not self._busy and self.active)

    def shutdown(self):
        worker = self._worker
        if worker is not None and worker.isRunning():
            worker.wait(5000)
        try:
            self.controller.shutdown()
        finally:
            self.active = False
            self.main_window.freegate_active = False
            if hasattr(self.main_window, "engine_switch"):
                self.main_window.engine_switch.setEnabled(True)
            if hasattr(self.main_window, "connect_button"):
                self.main_window.connect_button.setEnabled(True)
