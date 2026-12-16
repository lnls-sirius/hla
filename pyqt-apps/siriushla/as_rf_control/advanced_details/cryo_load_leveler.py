"""Cryogenic Load Leveler advanced details."""

from qtpy.QtCore import Qt
from qtpy.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
    QFrame,
)

from qtpy.QtGui import QColor

from ...widgets import (
    SiriusDialog,
    SiriusLabel,
    SiriusLineEdit,
    PyDMStateButton,
    SiriusLedState,
    SiriusTimePlot,
)
from ..custom_widgets import RFTitleFrame
from ..util import DEFAULT_STYLESHEET, SEC_2_CHANNELS


class CryoLoadLevelerDetails(SiriusDialog):
    """Cryogenic Load Leveler advanced details."""

    def __init__(self, parent=None, prefix="", section="", system=""):
        """Init."""
        super().__init__(parent)
        self.prefix = prefix
        self.prefix += "-" if prefix and not prefix.endswith("-") else ""
        self.section = section
        self.system = system
        self.chs = SEC_2_CHANNELS[self.section]
        self.setObjectName(self.section + "App")
        self.title = "Cryogenic Load Leveler Details"
        self.title += f" - {self.system}" if self.section == "SI" else ""
        self.setWindowTitle(self.title)
        if self.section == "SI":
            self.syst_dict = self.chs["CryoLoadLeveler"][self.system]
        self._setupui()

    def _setupui(self):
        self.setStyleSheet(DEFAULT_STYLESHEET)
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignTop)

        title_frame = RFTitleFrame(self, self.system)
        lay_title = QVBoxLayout(title_frame)
        lay_title.addWidget(
            QLabel(f"<h4>{self.title}</h4>", alignment=Qt.AlignCenter)
        )

        wid_controls = QWidget(self)
        wid_controls.setMinimumSize(1100, 600)
        wid_controls.setLayout(self._setupcontrollayout(self.syst_dict))

        lay.addWidget(title_frame)
        lay.addWidget(wid_controls)

    def _setupcontrollayout(self, chs_dict):
        main_lay = QVBoxLayout()
        main_lay.setAlignment(Qt.AlignTop)
        main_lay.setSpacing(9)

        gbox_mon = QGroupBox("CLL Monitoring")
        lay_control = QGridLayout()
        gbox_mon.setLayout(lay_control)

        gbox_pwr_ctrl = QGroupBox("CLL Power Control")
        lay_autoen = QGridLayout()
        gbox_pwr_ctrl.setLayout(lay_autoen)

        gbox_pwr = QGroupBox("Power Variation")
        lay_pwr = QGridLayout()
        gbox_pwr.setLayout(lay_pwr)

        graph_pwr = SiriusTimePlot(self)
        graph_pwr.setShowXGrid(True)
        graph_pwr.setShowYGrid(True)
        graph_pwr.setShowLegend(True)
        graph_pwr.setAutoRangeX(True)
        graph_pwr.setAutoRangeY(True)
        graph_pwr.setBackgroundColor(QColor(255, 255, 255))
        graph_pwr.setTimeSpan(1800)
        graph_pwr.maxRedrawRate = 2

        pwr_tags = ["Total Power", "Heater Power Mon", "Cavity Power"]

        for tag in pwr_tags:
            graph_pwr.addYChannel(
                y_channel=self.prefix + chs_dict[tag][0] + "-Mon",
                color=chs_dict[tag][1],
                name=tag,
                lineStyle=Qt.SolidLine,
                lineWidth=1,
            )

        graph_pwr.setLabel("left", "W")

        lay_pwr.addWidget(graph_pwr, 0, 0)

        sp_col = 1
        rb_col = 2
        mon_col = 3

        enable_lbl = QLabel(
            "<h4>Enable Control</h4>", alignment=Qt.AlignCenter
        )
        enable_btn = PyDMStateButton(
            self, init_channel=self.prefix + chs_dict["Auto Enable"] + "-Sel"
        )
        enable_sts = SiriusLedState(
            self, init_channel=self.prefix + chs_dict["Auto Enable"] + "-Sts"
        )

        lay_autoen.addWidget(enable_lbl, 0, 0, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(enable_btn, 0, 1, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(enable_sts, 0, 2, alignment=Qt.AlignCenter)

        lay_autoen.addWidget(self.horizontal_separator(), 1, 0, 1, 4)

        lay_autoen.addWidget(
            QLabel("<h4>SP</h4>", alignment=Qt.AlignCenter),
            2,
            sp_col,
            alignment=Qt.AlignCenter,
        )
        lay_autoen.addWidget(
            QLabel("<h4>RB</h4>", alignment=Qt.AlignCenter),
            2,
            rb_col,
            alignment=Qt.AlignCenter,
        )
        lay_autoen.addWidget(
            QLabel("<h4>Mon</h4>", alignment=Qt.AlignCenter),
            2,
            mon_col,
            alignment=Qt.AlignCenter,
        )

        total_power_lbl = QLabel(
            "<h4>Total Power Control</h4>", alignment=Qt.AlignCenter
        )
        total_pwr_sp = SiriusLineEdit(
            self, init_channel=self.prefix + chs_dict["Total Power"][0] + "-SP"
        )
        total_pwr_rb = SiriusLabel(
            self, init_channel=self.prefix + chs_dict["Total Power"][0] + "-RB"
        )
        total_pwr_mon = SiriusLabel(
            self,
            init_channel=self.prefix + chs_dict["Total Power"][0] + "-Mon",
        )

        lay_autoen.addWidget(total_power_lbl, 3, 0, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(total_pwr_sp, 3, sp_col, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(total_pwr_rb, 3, rb_col, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(
            total_pwr_mon, 3, mon_col, alignment=Qt.AlignCenter
        )

        deadband_pwr_lbl = QLabel(
            "<h4>Deadband</h4>", alignment=Qt.AlignCenter
        )
        deadband_pwr_sp = SiriusLineEdit(
            self, init_channel=self.prefix + chs_dict["Deadband"] + "-SP"
        )
        deadband_pwr_rb = SiriusLabel(
            self, init_channel=self.prefix + chs_dict["Deadband"] + "-RB"
        )

        lay_autoen.addWidget(deadband_pwr_lbl, 4, 0, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(
            deadband_pwr_sp, 4, sp_col, alignment=Qt.AlignCenter
        )
        lay_autoen.addWidget(
            deadband_pwr_rb, 4, rb_col, alignment=Qt.AlignCenter
        )

        lay_control.addWidget(
            QLabel("<h4>SP</h4>", alignment=Qt.AlignCenter),
            0,
            sp_col,
            alignment=Qt.AlignCenter,
        )
        lay_control.addWidget(
            QLabel("<h4>Mon</h4>", alignment=Qt.AlignCenter),
            0,
            mon_col,
            alignment=Qt.AlignCenter,
        )

        heater_lbl = QLabel("<h4>Heater Power</h4>", alignment=Qt.AlignCenter)
        heater_sp = SiriusLineEdit(
            self, init_channel=self.prefix + chs_dict["Heater Power SP"]
        )
        heater_mon = SiriusLabel(
            self,
            init_channel=self.prefix
            + chs_dict["Heater Power Mon"][0]
            + "-Mon",
        )

        lay_control.addWidget(heater_lbl, 1, 0, alignment=Qt.AlignCenter)
        lay_control.addWidget(heater_sp, 1, sp_col, alignment=Qt.AlignCenter)
        lay_control.addWidget(heater_mon, 1, mon_col, alignment=Qt.AlignCenter)

        cav_pwr_lbl = QLabel("<h4>Power Dissipated</h4>")
        cav_pwr_mon = SiriusLabel(
            self,
            init_channel=self.prefix + chs_dict["Cavity Power"][0] + "-Mon",
        )

        lay_control.addWidget(cav_pwr_lbl, 2, 0, alignment=Qt.AlignCenter)
        lay_control.addWidget(
            cav_pwr_mon, 2, mon_col, alignment=Qt.AlignCenter
        )

        main_lay.addWidget(gbox_pwr_ctrl)
        main_lay.addWidget(gbox_mon)
        main_lay.addWidget(gbox_pwr)

        return main_lay

    def horizontal_separator(self):
        """Create a horizontal separator line."""
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Plain)

        return line
