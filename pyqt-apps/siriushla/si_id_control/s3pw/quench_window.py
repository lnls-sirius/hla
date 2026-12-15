"""S3PW Quench Module."""

from qtpy.QtCore import Qt, QSize
from qtpy.QtWidgets import QGroupBox, QLabel, QGridLayout, QVBoxLayout

from pydm.widgets import PyDMPushButton


from siriushla.widgets import SiriusLedState

from siriushla.si_id_control.base import IDCommonDialog

from siriushla.si_id_control.s3pw.utils import QUENCH_PVS


class S3PWQuench(IDCommonDialog):
    """S3PW Quench Details."""

    def __init__(self, parent=None, prefix="", device="", title=""):
        """."""
        super().__init__(parent, prefix, device, title)

    def _setupUi(self):
        lay = QVBoxLayout()
        self.setLayout(lay)
        self.setContentsMargins(12, 0, 12, 12)
        self.setFixedSize(QSize(280, 320))

        lay.addWidget(self._createGBox("Details", QUENCH_PVS))

        force_btn = PyDMPushButton(
            self,
            init_channel=self.dev_pref.substitute(propty="ForceQuench-Cmd"),
        )
        force_btn.setText("Force Quench")
        force_btn.pressValue = 1
        force_btn.setMinimumSize(100, 40)

        lay.setSpacing(12)
        lay.addWidget(force_btn, alignment=Qt.AlignCenter)

    def _createGBox(self, title, labels):
        group = QGroupBox(title, self)
        lay = QGridLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        for idx, (lbl, pv) in enumerate(labels.items()):
            pvname = self.dev_pref.substitute(propty=pv)
            led = SiriusLedState(self, init_channel=pvname)
            led.setFixedSize(QSize(40, 40))
            label = QLabel(lbl, self)
            lay.addWidget(led, idx, 0, alignment=Qt.AlignVCenter)
            lay.addWidget(
                label, idx, 1, alignment=Qt.AlignLeft | Qt.AlignVCenter
            )

        return group
