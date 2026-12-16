"""BL AP TAT M1."""

import qtawesome as qta
from qtpy.QtCore import QSize, Qt
from qtpy.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from ..widgets import (
    PyDMLedMultiChannel,
    PyDMStateButton,
    SiriusLabel,
    SiriusLedState,
    SiriusPushButton,
    SiriusSpinbox,
)
from .util import DIRECTIONS, Mirror


class BLTATMirror(QWidget):
    """TATU Mirror Control Window."""

    def __init__(self, mirror, parent=None):
        """."""
        super().__init__(parent=parent)
        self.device = mirror
        self.mirror = Mirror(self.device)
        self.setWindowTitle('TATU Mirror Control')
        self.setObjectName('IDApp')

        self.setMaximumSize(700, 400)
        self.setMinimumSize(700, 400)

        self._setupUi()

    def _setupUi(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(16, 16, 16, 16)

        title = QLabel("TATU M1 Control")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-weight: bold; font-size: 12pt;")
        title.setMaximumHeight(30)

        main_lay.addWidget(title)
        main_lay.addWidget(self._setupMirrorCtrl())
        main_lay.addWidget(self._setupMotorCtrl())

    def _setupMirrorCtrl(self):
        grp = QGroupBox('Mirror State')
        lay = QGridLayout(grp)

        ln = 0
        for direction in DIRECTIONS.values():
            limits = direction.get('Limits', dict())
            ch2val = dict()
            for _, pv in limits.items():
                ch2val[pv] = {'value': True, 'comp': 'eq'}

            led = PyDMLedMultiChannel(self, channels2values=ch2val)
            led.setOffColor(SiriusLedState.DarkGreen)

            btn = SiriusPushButton(self, self.mirror)
            btn.pressValue = direction['Value']
            btn.setIcon(qta.icon(direction['Icon']))
            btn.setText(f' Move {direction["Name"]}')
            btn.setStyleSheet('font-weight: bold;')
            btn.setIconSize(QSize(30, 30))
            btn.setMaximumSize(220, 45)
            btn.setMinimumSize(220, 45)

            btn.setToolTip(
                f"{direction['Name']} mirror motor position"
                f", sending to {direction['Value']} mm\n"
                "Light Green Led -> Motor sensor activated\n"
                "Dark Green Led -> Motor out of desired position"
            )

            lbl = QLabel(f'<h3>({direction["Description"]})</h3>')
            lay.addWidget(btn, 0, ln, alignment=Qt.AlignCenter)
            _lay = QHBoxLayout()
            _lay.addWidget(led)
            _lay.addWidget(lbl)
            lay.addLayout(_lay, 1, ln, alignment=Qt.AlignCenter)
            ln += 1

        return grp

    def _setupMotorCtrl(self):
        grp = QGroupBox('Motor Control')
        lay = QHBoxLayout(grp)

        qtac = Qt.AlignCenter

        pos = QGroupBox('Position', grp)
        _lay = QGridLayout(pos)
        _lay.setContentsMargins(8, 8, 8, 8)
        _lay.addWidget(QLabel('<h3>SP</h3>'), 0, 0, alignment=qtac)
        _lay.addWidget(QLabel('<h3>Mon</h3>'), 0, 1, alignment=qtac)

        sp = SiriusSpinbox(self, self.mirror.set)
        sp.setToolTip("Mirror motor position setpoint")

        rb = SiriusLabel(self, self.mirror.rbv, keep_unit=True)
        rb.showUnits = True
        stop = SiriusPushButton(self, self.mirror.stop)
        stop.pressValue = 1
        stop.setText(" STOP")
        stop.setIcon(qta.icon('fa5.stop-circle'))
        stop.setStyleSheet('font-weight: bold;')

        _lay.addWidget(sp, 1, 0, alignment=qtac)
        _lay.addWidget(rb, 1, 1, alignment=qtac)
        _lay.addWidget(stop, 2, 0, 1, 2)

        lay.addWidget(pos)

        servo = QGroupBox('Servo', grp)
        _sp = PyDMStateButton(self, self.mirror.enbl)
        _sp.setToolTip('Mirror motor enable/disable control')
        _lay = QGridLayout(servo)
        _lay.addWidget(QLabel('<h3>Enable Control</h3>'), 0, 0)
        _lay.addWidget(_sp, 0, 1)

        lay.addWidget(servo)

        return grp
