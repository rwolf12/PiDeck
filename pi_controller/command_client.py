import os
from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply


class CommandClient(QObject):
    # endpoint, success, message
    finished = Signal(str, bool, str)

    def __init__(self, base_url, parent=None):
        super().__init__(parent)
        self.base_url = base_url.rstrip("/")
        self.manager = QNetworkAccessManager(self)
        self.token = os.environ.get("PIDECK_TOKEN", "").strip()
        if not self.token:
            raise RuntimeError("PIDECK_TOKEN is not set")

    def send(self, method, endpoint):
        request = QNetworkRequest(QUrl(self.base_url + endpoint))
        request.setTransferTimeout(3000)  # give up after 3 seconds

        request.setRawHeader(b"Authorization", f"Bearer {self.token}".encode())

        if method == "POST":
            reply = self.manager.post(request, b"")
        elif method == "GET":
            reply = self.manager.get(request)
        else:
            self.finished.emit(endpoint, False, f"Unsupported method: {method}")
            return

        reply.finished.connect(lambda: self._on_finished(reply, endpoint))

    def _on_finished(self, reply, endpoint):
        if reply.error() == QNetworkReply.NetworkError.NoError:
            self.finished.emit(endpoint, True, "OK")
        else:
            self.finished.emit(endpoint, False, reply.errorString())
        reply.deleteLater()