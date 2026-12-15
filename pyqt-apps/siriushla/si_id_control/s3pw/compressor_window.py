"""S3PW Compressors Module."""

from qtpy.QtCore import Qt
from qtpy.QtWidgets import QGroupBox, QLabel, QWidget, QGridLayout


from siriushla.widgets import PyDMStateButton, SiriusLedState

from siriushla.si_id_control.base import IDCommonDialog


class S3PWCompressors(IDCommonDialog):
    """."""

    COMPRESSORS = {
        "All": {"name": "Start Group", "pv": "AllCompEnbl"},
        "Comp1": {"name": "Compressor 1", "pv": "Comp1Enbl"},
        "Comp2": {"name": "Compressor 2", "pv": "Comp2Enbl"},
        "Comp3": {"name": "Compressor 3", "pv": "Comp3Enbl"},
        "Comp4": {"name": "Compressor 4", "pv": "Comp4Enbl"},
    }

    def __init__(self, parent=None, prefix="", device="", title=""):
        """."""
        super().__init__(parent, prefix, device, title)

    def _setupUi(self):
        lay = QGridLayout()
        self.setLayout(lay)

        lay.addWidget(self._compressorGroupDetail())

    def _compressorGroupDetail(self) -> QGroupBox:
        group = QGroupBox("Compressors Group")
        group.setMinimumHeight(360)
        group.setMinimumWidth(320)
        lay = QGridLayout(group)

        self._createCompressor(self.COMPRESSORS["All"], lay, 0)
        self._createCompressor(self.COMPRESSORS["Comp1"], lay, 1)
        self._createCompressor(self.COMPRESSORS["Comp2"], lay, 2)
        self._createCompressor(self.COMPRESSORS["Comp3"], lay, 3)
        self._createCompressor(self.COMPRESSORS["Comp4"], lay, 4)

        return group

    def _createCompressor(self, comp: dict, lay: QWidget, row: int) -> None:
        label = QLabel(comp["name"], alignment=Qt.AlignHCenter)
        btn = PyDMStateButton(
            self,
            init_channel=self.dev_pref.substitute(propty=f"{comp['pv']}-Sel"),
        )
        led = SiriusLedState(
            self,
            init_channel=self.dev_pref.substitute(propty=f"{comp['pv']}-Sts"),
        )
        lay.addWidget(label, row, 0)
        lay.addWidget(btn, row, 1)
        lay.addWidget(led, row, 2, alignment=Qt.AlignLeft)
