"""S3PW Heaters Module."""

from qtpy.QtCore import Qt
from qtpy.QtWidgets import (
    QGroupBox,
    QLabel,
    QGridLayout,
    QSizePolicy,
    QVBoxLayout,
    QSpacerItem,
)

from siriushla.widgets import SiriusLabel, SiriusLedState, PyDMStateButton

from siriuspy.namesys import SiriusPVName

from siriushla.si_id_control.base import IDCommonDialog


class S3PWHeaters(IDCommonDialog):
    """S3PW Heaters Details."""

    def __init__(self, parent=None, prefix="", device="", title=""):
        """."""
        super().__init__(parent, prefix, device, title)
        self.setMinimumWidth(1000)

    def _setupUi(self):
        lay = QVBoxLayout()
        self.setLayout(lay)

        lay.addWidget(self._controlGroup())
        lay.addWidget(self._statusGroup())

    def _controlGroup(self) -> QGroupBox:
        gbox = QGroupBox("Controllers", self)
        glay = QGridLayout(gbox)

        lb_glob = QLabel("Heaters Control", alignment=Qt.AlignCenter)
        bt_idffglob = PyDMStateButton(
            self,
            init_channel=self.dev_pref.substitute(propty="WarmUpEnbl-Sel"),
        )
        led_idffglob = SiriusLedState(
            self,
            init_channel=self.dev_pref.substitute(propty="WarmUpEnbl-Sts"),
        )
        glay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            0,
            alignment=Qt.AlignRight | Qt.AlignVCenter,
        )
        glay.addWidget(lb_glob, 0, 1)
        glay.addWidget(bt_idffglob, 0, 2)
        glay.addWidget(led_idffglob, 0, 3)
        glay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            4,
            alignment=Qt.AlignRight | Qt.AlignVCenter,
        )

        lb_glob = QLabel("Demag", alignment=Qt.AlignCenter)
        bt_idffglob = PyDMStateButton(
            self, init_channel=self.dev_pref.substitute(propty="DemagEnbl-Sel")
        )
        led_idffglob = SiriusLedState(
            self, init_channel=self.dev_pref.substitute(propty="DemagEnbl-Sts")
        )
        glay.addWidget(lb_glob, 0, 5)
        glay.addWidget(bt_idffglob, 0, 6)
        glay.addWidget(led_idffglob, 0, 7)
        glay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            8,
            alignment=Qt.AlignRight | Qt.AlignVCenter,
        )

        return gbox

    def _statusGroup(self) -> QGroupBox:
        gbox = QGroupBox("Heaters Status", self)
        glay = QGridLayout(gbox)

        ld_hist = QLabel("<h4>Histerese</h4>", self)
        ld_volt = QLabel("<h4>Voltage</h4>", self)
        ld_curr = QLabel("<h4>Current</h4>", self)
        ld_pwr = QLabel("<h4>Power</h4>", self)

        glay.addWidget(ld_hist, 1, 0, alignment=Qt.AlignRight)
        glay.addWidget(ld_volt, 2, 0, alignment=Qt.AlignRight)
        glay.addWidget(ld_curr, 3, 0, alignment=Qt.AlignRight)
        glay.addWidget(ld_pwr, 4, 0, alignment=Qt.AlignRight)

        details = [
            "<h4>Cold Bus</h4><h4>(Heater 1)</h4>",
            "<h4>Bottom Yoke</h4><h4>(Heater 2)</h4>",
            "<h4>Base Frame</h4><h4>(Heater 3)</h4>",
            "<h4>Chamber Support</h4><h4>(Heater 4)</h4>",
            "<h4>Shield 20K</h4><h4>(Heater 5)</h4>",
            "<h4>Shield 60K</h4><h4>(Heater 6)</h4>",
        ]

        heaters = [
            "ColdBus",
            "BottomYoke",
            "BaseFrame",
            "ChamberSup",
            "20KShield",
            "60KShield",
        ]

        for idx, title in enumerate(details):
            col = idx + 1
            title = QLabel(title, self)

            hist = self.dev_pref.substitute(propty=f"{heaters[idx]}Hist-Mon")
            hist_pv = self._createReadback(hist)
            volt = self.dev_pref.substitute(
                propty=f"Heat{col}_{heaters[idx]}Volt-Mon"
            )
            volt_pv = self._createReadback(volt)
            curr = self.dev_pref.substitute(
                propty=f"Heat{col}_{heaters[idx]}Curr-Mon"
            )
            curr_pv = self._createReadback(curr)
            pwr = self.dev_pref.substitute(
                propty=f"Heat{col}_{heaters[idx]}Pwr-Mon"
            )
            pwr_pv = self._createReadback(pwr)

            glay.addWidget(title, 0, col)
            glay.addWidget(hist_pv, 1, col)
            glay.addWidget(volt_pv, 2, col)
            glay.addWidget(curr_pv, 3, col)
            glay.addWidget(pwr_pv, 4, col)

        gbox.setStyleSheet(
            "QLabel{qproperty-alignment: AlignCenter; max-width: 12em;}"
        )

        return gbox

    def _createReadback(self, pv: SiriusPVName) -> SiriusLabel:
        lbl = SiriusLabel(self, init_channel=pv, keep_unit=True)
        lbl.showUnits = True
        lbl.precisionFromPV = False
        lbl.precision = 3
        lbl.setAlignment(Qt.AlignCenter)
        return lbl
