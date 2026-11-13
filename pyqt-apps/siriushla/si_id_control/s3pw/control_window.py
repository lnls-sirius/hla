"""S3PW Control Module."""

import qtawesome as qta

from qtpy.QtCore import Qt, QSize
from qtpy.QtWidgets import (
    QFrame,
    QGroupBox,
    QLabel,
    QSizePolicy,
    QWidget,
    QPushButton,
    QHBoxLayout,
    QGridLayout,
    QVBoxLayout,
    QSpacerItem,
    QCheckBox,
)

from pydm.widgets import PyDMPushButton, PyDMLabel

from siriushla.util import connect_window
from siriushla.widgets import (
    SiriusLedAlert,
    SiriusLabel,
    SiriusLedState,
    SiriusTimePlot,
    PyDMLedMultiChannel,
)

from siriushla.si_id_control.base import (
    IDCommonControlWindow,
    IDCommonSummaryBase,
    IDCommonSummaryHeader,
    IDCommonSummaryWidget,
)

from siriushla.as_ps_control import PSDetailWindow

from .interlocks_window import S3PWInterlocks
from .compressor_window import S3PWCompressors
from .heaters_window import S3PWHeaters
from .quench_window import S3PWQuench
from .ramp_window import S3PWRamp
from .vacuum_window import S3PWVacuum
from .utils import MAIN_CONTROL_PVS, Temperatures


class S3PWControlWindow(IDCommonControlWindow):
    """S3PW Control Window."""

    def _setupUi(self):
        self.temp = Temperatures(self.dev_pref)

        cwid = QWidget()
        self.setCentralWidget(cwid)
        lay = QVBoxLayout(cwid)
        self.sizeHint()

        label_title = QLabel(
            "<h3>" + self._device + " Control - " + self._beamline + "</h3 >",
            self,
            alignment=Qt.AlignCenter,
        )
        label_title.setStyleSheet("max-height:1.29em;")

        lay.addWidget(label_title, Qt.AlignCenter)
        lay.addWidget(self._s3pwContent())

    def sizeHint(self):
        """."""
        return QSize(1450, 570)

    def _s3pwContent(self):
        frame = QFrame()
        frame.sizeHint()
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(0, 0, 0, 0)

        lay.addWidget(self._graphFrame())
        lay.addWidget(self._subsystemsFrame())

        return frame

    def _graphFrame(self):
        frame = QFrame()
        frame.setMinimumWidth(600)
        lay = QVBoxLayout(frame)

        lay.addWidget(self._temperatureGroup())

        return frame

    def _temperatureGroup(self):
        group = QGroupBox("Temperature")
        lay = QGridLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        self.timeplot = SiriusTimePlot(parent=self, background="w")
        self.timeplot.setCurves(self.temp.get_curves())

        self.timeplot.showLegend = True
        self.timeplot.autoRangeY = True
        self.timeplot.showXGrid = True
        self.timeplot.showYGrid = True
        self.timeplot.setLabel(
            "left", text="Temperature", units="K", color="gray"
        )

        lay.addWidget(self.timeplot, 0, 0)
        lay.addWidget(self._plot_items(self.temp.REGION_TEMPS, self.timeplot))
        self.btns["Central Coil"].setChecked(True)

        return group

    def _plot_items(self, items: dict, plot: SiriusTimePlot) -> QFrame:
        frame = QFrame()
        lay = QGridLayout(frame)

        lay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            0,
            alignment=Qt.AlignVCenter,
        )

        curves = []
        self.btns = {}
        col = 0
        for temp in items:
            name = temp["name"]
            conj = []
            for _key, value in temp.items():
                try:
                    curve = plot.findCurve(value["channel"])
                    conj.append(curve)
                except Exception:
                    continue
            curves.append([name, conj])
            btn = QCheckBox(name, self)
            active = next((value for key, value in curves if key == name))
            for crv in active:
                btn.toggled.connect(crv.setVisible)
                for sample, label in plot._legend.items:
                    if sample.item == crv:
                        btn.toggled.connect(sample.setVisible)
                        btn.toggled.connect(label.setVisible)
                        break
            btn.ps = btn.text()
            self.btns[name] = btn
            btn.toggled.emit(False)
            lay.addWidget(btn, 0, col + 1)
            col += 1

        lay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            col + 1,
            alignment=Qt.AlignVCenter,
        )

        return frame

    def _subsystemsFrame(self):
        frame = QFrame()
        frame.setFixedWidth(540)
        lay = QVBoxLayout(frame)

        uframe = QFrame()
        upper_lay = QHBoxLayout(uframe)
        upper_lay.setContentsMargins(0, 0, 0, 0)
        upper_lay.setSpacing(9)

        lframe = QFrame()
        llay = QGridLayout(lframe)
        llay.setContentsMargins(0, 0, 0, 0)
        llay.addWidget(self._vacuumGroup(), 0, 0)
        llay.addWidget(self._quenchGroup(), 1, 0)
        llay.addWidget(self._compressorGroup(), 2, 0)

        rframe = QFrame()
        rlay = QGridLayout(rframe)
        rlay.setContentsMargins(0, 0, 0, 0)
        rlay.addWidget(self._interlockGroup(), 0, 1)
        rlay.addWidget(self._heaterGroup(), 1, 1)

        upper_lay.addWidget(lframe)
        upper_lay.addWidget(rframe)

        lay.addWidget(uframe)
        lay.addWidget(self._powerGroup())

        return frame

    def _vacuumGroup(self):
        group = QGroupBox("Vacuum")
        lay = QGridLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        self._createStsDetail(
            "Vacuum Window", "VacIntlk-Mon", lay, 0, S3PWVacuum
        )

        return group

    def _compressorGroup(self):
        group = QGroupBox("Compressor")
        lay = QGridLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        self._createStsDetail(
            "Compressors Window", "CompIntlk-Mon", lay, 0, S3PWCompressors
        )

        return group

    def _powerGroup(self):
        group = QGroupBox("Power Supplies")
        lay = QVBoxLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        tframe = QFrame()
        hist_lay = QGridLayout(tframe)
        hist_lay.setContentsMargins(0, 0, 0, 16)

        self._createStsDetail(
            "Power Supplies Window", "WarmUpInit-Mon", hist_lay, 0, S3PWRamp
        )

        bframe = QFrame()
        glay = QGridLayout(bframe)
        glay.setContentsMargins(0, 0, 0, 0)

        glay.addWidget(
            QLabel("<h4>Details</h4>", self, alignment=Qt.AlignCenter), 0, 0
        )
        glay.addWidget(
            QLabel("<h4>Current-Mon</h4>", self, alignment=Qt.AlignCenter),
            0,
            1,
        )
        glay.addWidget(
            QLabel("<h4>PwrState</h4>", self, alignment=Qt.AlignCenter), 0, 2
        )
        glay.addWidget(
            QLabel("<h4>OpMode</h4>", self, alignment=Qt.AlignCenter), 0, 3
        )
        glay.addWidget(
            QLabel("<h4>Interlocks</h4>", self, alignment=Qt.AlignCenter), 0, 4
        )
        glay.addWidget(
            QLabel("<h4>Reset</h4>", self, alignment=Qt.AlignCenter), 0, 5
        )

        row = 1
        for title, pv_info in MAIN_CONTROL_PVS.items():
            label = QLabel(
                title, self, alignment=Qt.AlignRight | Qt.AlignVCenter
            )
            glay.addWidget(label, row, 0)

            if isinstance(pv_info, dict):
                if "Cmd" in pv_info:
                    self._createCmdBtns(pv_info, glay, row)
                elif "StateMon" in pv_info:
                    self._createLedState(pv_info, glay, row)
                else:
                    self._createParam(pv_info, glay, row)
            else:
                raise NotImplementedError
            row += 1

        lay.addWidget(tframe)
        lay.addWidget(bframe)

        return group

    def _heaterGroup(self):
        group = QGroupBox("Heaters")
        lay = QVBoxLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        tframe = QFrame()
        tlay = QGridLayout(tframe)
        tlay.setContentsMargins(0, 0, 0, 16)

        self._createStsDetail(
            "Heaters Window", "WarmUpInit-Mon", tlay, 0, S3PWHeaters
        )

        bframe = QFrame()
        glay = QGridLayout(bframe)
        glay.setContentsMargins(0, 0, 0, 0)

        heaters_led = SiriusLedState(
            self,
            init_channel=self.dev_pref.substitute(propty="WarmUpEnbl-Sts"),
        )
        heaters_led.setFixedSize(QSize(30, 30))
        heaters_lb = QLabel(
            "Heaters Control", alignment=Qt.AlignLeft | Qt.AlignVCenter
        )
        glay.addWidget(heaters_led, 0, 0)
        glay.addWidget(heaters_lb, 0, 1)

        demag_led = SiriusLedState(
            self, init_channel=self.dev_pref.substitute(propty="DemagEnbl-Sts")
        )
        demag_led.setFixedSize(QSize(30, 30))
        demag_lb = QLabel("Demag", alignment=Qt.AlignLeft | Qt.AlignVCenter)
        glay.addWidget(demag_led, 1, 0)
        glay.addWidget(demag_lb, 1, 1)

        lay.addWidget(tframe)
        lay.addWidget(bframe)

        return group

    def _quenchGroup(self):
        group = QGroupBox("Quench")
        lay = QGridLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        self._createStsDetail(
            "Quench Window", "QDSIntlk-Mon", lay, 0, S3PWQuench
        )

        return group

    def _interlockGroup(self):
        group = QGroupBox("Interlock")
        lay = QVBoxLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        tframe = QFrame()
        hist_lay = QGridLayout(tframe)
        hist_lay.setContentsMargins(0, 0, 0, 16)

        self._createStsDetail(
            "Interlocks Window", "GlobIntlk-Mon", hist_lay, 0, S3PWInterlocks
        )
        hist_lay.setVerticalSpacing(20)

        bframe = QFrame()
        glay = QGridLayout(bframe)
        glay.setContentsMargins(0, 0, 0, 0)

        remote_reset_btn = PyDMPushButton(self, label=" Reset")
        remote_reset_btn.setIcon(qta.icon("mdi.autorenew"))
        remote_reset_btn.setIconSize(QSize(24, 24))
        remote_reset_btn.setMaximumWidth(200)
        remote_reset_btn.channel = self.dev_pref.substitute(
            propty="RemoteReset-Cmd"
        )
        remote_reset_btn.pressValue = 1
        glay.addWidget(remote_reset_btn, 0, 0, alignment=Qt.AlignCenter)

        lay.addWidget(tframe)
        lay.addWidget(bframe)

        return group

    def _createStatusComponents(self, pvname, label):
        lbl = QLabel(f"{label}", self)
        led = SiriusLedAlert(self, pvname)
        btn = QPushButton("", self)
        btn.setIcon(qta.icon("fa.external-link-square"))
        btn.setIconSize(QSize(22, 22))

        return lbl, led, btn

    def _createCmdBtns(self, pv_info, lay, row):
        btn = PyDMPushButton(self, label="")
        btn.channel = self.dev_pref.substitute(propty=pv_info["Cmd"])
        btn.pressValue = 1
        btn.setIconSize(QSize(20, 20))
        btn.setMaximumWidth(25)
        btn.setStyleSheet(
            "#Start{min-width:30px; max-width:30px; icon-size:25px;}"
        )
        lay.addWidget(btn, row, 1, 1, 4)

    def _createLedState(self, pv_info, lay, row):
        pvname = self.dev_pref.substitute(propty=pv_info["StateMon"])
        led = SiriusLedState(self, init_channel=pvname)
        lay.addWidget(led, row, 1, alignment=Qt.AlignLeft)

    def _createParam(self, pv_info, lay, row):
        if "Name" in pv_info:
            detail_bt = QPushButton(self)
            name = pv_info["Name"]
            detail_bt.setText(name)
            detail_bt.setToolTip(f"Open {name} Details")
            psname = self.dev_pref.substitute(propty=name)
            connect_window(detail_bt, PSDetailWindow, self, psname=psname)
            lay.addWidget(detail_bt, row, 0)

        if "Current" in pv_info:
            self._createReadback(pv_info["Current"], lay, row, 1)

        if "PwrState" in pv_info:
            pvname = self.dev_pref.substitute(propty=pv_info["PwrState"])
            led = SiriusLedState(self, init_channel=pvname)
            lay.addWidget(led, row, 2, alignment=Qt.AlignCenter)

        if "OpMode" in pv_info:
            self._createReadback(pv_info["OpMode"], lay, row, 3)

        if "Interlocks" in pv_info:
            glay = QGridLayout()
            glay.setSpacing(0)
            lay.addLayout(glay, row, 4)
            interlocks = pv_info["Interlocks"]
            for col, (_lbl, pv) in enumerate(interlocks.items()):
                interlock = self.dev_pref.substitute(propty=pv)
                led = SiriusLedAlert(self, init_channel=interlock)
                glay.addWidget(led, 0, col, alignment=Qt.AlignCenter)

        if "Reset" in pv_info:
            pvname = self.dev_pref.substitute(propty=pv_info["Reset"])
            btn = PyDMPushButton(self, label=pv_info.get("Lbl", ""))
            icon = pv_info.get("icon", "")
            if icon:
                btn.setIcon(qta.icon(icon))
                btn.setIconSize(QSize(24, 24))
            btn.channel = pvname
            btn.pressValue = 1
            btn.setMaximumWidth(300)
            btn.setStyleSheet(
                "#Start{min-width:30px; max-width:30px; icon-size:25px;}"
            )
            lay.addWidget(btn, row, 5, 1, 1)

    def _createReadback(self, pv, lay, row, col):
        pvname = self.dev_pref.substitute(propty=pv)
        lbl = SiriusLabel(self, init_channel=pvname, keep_unit=True)
        lbl.showUnits = True
        lbl.setAlignment(Qt.AlignCenter)
        lay.addWidget(lbl, row, col, 1, 1)

    def _createStsDetail(self, title, pv, lay, row, window):
        pvname = self.dev_pref.substitute(propty=pv)
        lbl, led, btn = self._createStatusComponents(pvname, "Status")
        lay.addWidget(lbl, row, 0, alignment=Qt.AlignRight | Qt.AlignVCenter)
        lay.addWidget(led, row, 1, alignment=Qt.AlignLeft | Qt.AlignVCenter)
        lay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            row,
            3,
            alignment=Qt.AlignRight | Qt.AlignVCenter,
        )
        lay.addWidget(btn, row, 4, alignment=Qt.AlignRight | Qt.AlignVCenter)
        btn.setToolTip(f"Open {title}")
        connect_window(
            btn,
            window,
            parent=self,
            prefix=self._prefix,
            device=self._device,
            title=f"{self.dev_pref} {title}",
        )


class S3PWSummaryBase(IDCommonSummaryBase):
    """S3PW Summary Base Widget."""

    MODEL_WIDTHS = (
        ("Alarms", 4),
        ("PSCenCoil", 6),
        ("PSLatCoil", 6),
        ("Ramping", 4),
    )

    def __init__(self, parent=None):
        """Init."""
        super().__init__(parent)
        self.setObjectName("IDApp")
        model_headers = list()
        for title, width in self.MODEL_WIDTHS:
            model_headers.append((title, width))
        self.prop2width = (("Beamline", 9), ("Device", 9)) + tuple(
            model_headers
        )


class S3PWSummaryHeader(IDCommonSummaryHeader, S3PWSummaryBase):
    """S3PW Summary Header."""


class S3PWSummaryWidget(IDCommonSummaryWidget, S3PWSummaryBase):
    """S3PW Summary Widget."""

    def _get_widgets(self, prop):
        wids, orientation = super()._get_widgets(prop)
        if prop == "Alarms":
            led = SiriusLedAlert(
                self, self.dev_pref.substitute(propty="GlobIntlk-Mon")
            )
            wids.append(led)
        elif prop == "PSCenCoil":
            lbl = PyDMLabel(
                self, self.dev_pref.substitute(propty="PSCenCoilCurrent-Mon")
            )
            lbl.showUnits = True
            wids.append(lbl)
        elif prop == "PSLatCoil":
            lbl = PyDMLabel(
                self, self.dev_pref.substitute(propty="PSLatCoilCurrent-Mon")
            )
            lbl.showUnits = True
            wids.append(lbl)
        elif prop == "Ramping":
            lbl = getRampingPV(self, self.dev_pref)
            wids.append(lbl)
        return wids, orientation


def getRampingPV(parent, device):
    """."""
    ch2val = dict()

    ch2val[
        device.substitute(propty=MAIN_CONTROL_PVS["PS CenCoil"]["OpMode"])
    ] = {"value": 3, "comp": "eq"}
    ch2val[
        device.substitute(propty=MAIN_CONTROL_PVS["PS LatCoil"]["OpMode"])
    ] = {"value": 3, "comp": "eq"}

    led = PyDMLedMultiChannel(parent, channels2values=ch2val)
    led.setOffColor(led.DarkGreen)
    led.setOnColor(led.LightGreen)

    return led
