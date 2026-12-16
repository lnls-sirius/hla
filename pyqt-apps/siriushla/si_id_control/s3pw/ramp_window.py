"""S3PW Ramp Module."""

from qtpy.QtCore import Qt
from qtpy.QtWidgets import (
    QFrame,
    QGroupBox,
    QLabel,
    QSizePolicy,
    QPushButton,
    QHBoxLayout,
    QGridLayout,
    QSpacerItem,
    QCheckBox,
)

from siriushla.widgets import SiriusTimePlot

from siriushla.si_id_control.base import IDCommonDialog

from .utils import MAIN_CONTROL_PVS, PowerSupplies, Correctors

from typing import Union


class S3PWRamp(IDCommonDialog):
    """S3PW Interlocks Details."""

    def __init__(self, parent=None, prefix="", device="", title=""):
        """."""
        super().__init__(parent, prefix, device, title)

    def _setupUi(self) -> None:
        self.ps = PowerSupplies(self.dev_pref)
        self.corrs = Correctors(self.dev_pref)

        lay = QHBoxLayout()
        self.setLayout(lay)

        lay.addWidget(
            self._create_graph_group(
                "Power Supplies", self.ps, MAIN_CONTROL_PVS
            )
        )
        lay.addWidget(
            self._create_graph_group(
                "Correctors", self.corrs, MAIN_CONTROL_PVS
            )
        )

    def _plot_settings(self, items: dict, plot: SiriusTimePlot) -> QFrame:
        frame = QFrame()
        lay = QGridLayout(frame)

        lay.addWidget(self._plot_items(items, plot), 0, 0)
        lay.addWidget(self._time_settings(plot), 1, 0)

        return frame

    def _plot_items(self, items: dict, plot: SiriusTimePlot) -> QFrame:
        frame = QFrame()
        lay = QGridLayout(frame)

        lay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            0,
            alignment=Qt.AlignRight | Qt.AlignVCenter,
        )

        for idx, (_key, value) in enumerate(items.items()):
            name = value["Name"]
            curve = plot.findCurve(
                self.dev_pref.substitute(propty=value["Current"])
            )
            btn = QCheckBox(name, self)
            btn.setChecked(True)
            btn.toggled.connect(curve.setVisible)
            btn.ps = btn.text()
            lay.addWidget(btn, 0, idx + 1)

        lay.addItem(
            QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum),
            0,
            3,
            alignment=Qt.AlignRight | Qt.AlignVCenter,
        )

        return frame

    def _create_graph_group(
        self, name: str, curves: Union[PowerSupplies, Correctors], items: dict
    ) -> QGroupBox:
        group = QGroupBox(name)
        group.setMinimumSize(500,500)
        lay = QGridLayout(group)
        lay.setContentsMargins(12, 12, 12, 12)

        graph = SiriusTimePlot(parent=self, background="w")
        graph.setCurves(curves.get_all())
        graph.setTimeSpan(60)

        graph.showLegend = True
        graph.autoRangeY = True
        graph.showXGrid = True
        graph.showYGrid = True
        graph.setLabel("left", text="Current", units="A", color="gray")

        lay.addWidget(graph, 0, 0)
        lay.addWidget(self._plot_settings(items, graph), 1, 0)

        return group

    def _time_settings(self, plot: SiriusTimePlot) -> QFrame:
        frame = QFrame()
        lay = QGridLayout(frame)

        time_lbl = QLabel("Time Scale: ", self)
        minute_btn = QPushButton("1 min", self)
        minute_btn.clicked.connect(lambda: plot.setTimeSpan(60))
        quarter_btn = QPushButton("15 min", self)
        quarter_btn.clicked.connect(lambda: plot.setTimeSpan(60 * 15))
        half_btn = QPushButton("30 min", self)
        half_btn.clicked.connect(lambda: plot.setTimeSpan(60 * 30))
        hour_btn = QPushButton("1 hour", self)
        hour_btn.clicked.connect(lambda: plot.setTimeSpan(60 * 60))

        lay.addWidget(
            time_lbl, 0, 0, alignment=Qt.AlignRight | Qt.AlignVCenter
        )
        lay.addWidget(minute_btn, 0, 1)
        lay.addWidget(quarter_btn, 0, 2)
        lay.addWidget(half_btn, 0, 3)
        lay.addWidget(hour_btn, 0, 4)

        return frame
