"""BL AP TAT M1."""

import qtawesome as qta
from pydm.widgets import PyDMLabel
from qtpy.QtCore import QSize, Qt
from qtpy.QtWidgets import (
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
    QLineEdit,
)
from siriuspy.namesys import SiriusPVName

from ..util import connect_window
from ..widgets import (
    PyDMLedMultiChannel,
    PyDMStateButton,
    SiriusDialog,
    SiriusEnumComboBox,
    SiriusLabel,
    SiriusLedState,
    SiriusPushButton,
    SiriusSpinbox,
)
from .util import DIRECTIONS, Mirror

PV = SiriusPVName('SI-Glob:AP-TuneCorr:RefTune{}')
PV_SP = PV.substitute(propty_suffix='SP')
PV_RB = PV.substitute(propty_suffix='RB')

PVTAT = 'TAT:A:PP01:A'


class _BLTATMirror(QWidget):
    """TATU Mirror Control Window."""

    def __init__(self, mirror, parent=None):
        """."""
        super().__init__(parent=parent)
        self.device = mirror
        self.mirror = Mirror(self.device)
        self.setWindowTitle('TATU Mirror Control')
        self.setObjectName('IDApp')

        self.setMaximumSize(640, 340)
        self.setMinimumSize(640, 340)

        self._setupUi()

    def _setupUi(self):
        window_lay = QVBoxLayout()
        window_lay.setContentsMargins(0,0,0,0)
        main_lay = QVBoxLayout()
        main_lay.setContentsMargins(16,16,16,8)

        main_frame = QFrame()
        main_frame.setLayout(main_lay)

        title = QLabel("TATU M1 Control")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-weight: bold; font-size: 12pt;")
        title.setMaximumHeight(30)

        main_lay.addWidget(title)
        main_lay.addWidget(self._setupControl())

        self.btn_cfg = QPushButton(
            qta.icon('fa5s.ellipsis-h'), ' Extra settings', self)
        self.btn_cfg.setObjectName('btn')
        self.btn_cfg.setStyleSheet('#btn{icon-size:20px;}')
        connect_window(
            self.btn_cfg, BLTATSettingsDialog, self,
            device=self.device)

        main_lay.addWidget(self.btn_cfg)

        window_lay.addWidget(main_frame)
        self.setLayout(window_lay)

    def _setupControl(self):
        control_lay = QVBoxLayout()

        control_frame = QFrame()
        control_frame.setLayout(control_lay)

        control_lay.addWidget(self._setupMirrorState())
        control_lay.addWidget(self._setupMotor())

        return control_frame

    def _setupMirrorState(self):
        mirror_state_lay = QHBoxLayout()

        mirror_state_frame = QGroupBox("Mirror state")
        mirror_state_frame.setLayout(mirror_state_lay)

        up_frame = self.set_elevate_bundle(DIRECTIONS['Up'])
        down_frame = self.set_elevate_bundle(DIRECTIONS['Down'])

        mirror_state_lay.addWidget(up_frame)
        mirror_state_lay.addWidget(down_frame)

        return mirror_state_frame

    def set_elevate_bundle(self, direction):
        frame = QFrame()
        layout = QVBoxLayout(frame)
        layout.setAlignment(Qt.AlignCenter)

        frame.setToolTip(
            f"{direction['Name']} mirror motor position, sending to {direction['Value']} mm\n"
            f"Light Green Led -> Motor sensor activated\n"
             "Dark Green Led -> Motor out of desired position")

        limits = direction.get('Limits', {})
        ch2val = dict()
        for key, pv in limits.items():
            ch2val[pv] = {'value': True, 'comp': 'eq'}
        
        led = PyDMLedMultiChannel(self, channels2values=ch2val)
        led.setOffColor(SiriusLedState.DarkGreen)

        button = SiriusPushButton(
            init_channel=self.mirror.set)
        button.pressValue = direction['Value']
        button.setText(f" {direction['Name']}")
        button.setIcon(qta.icon(direction['Icon']))
        button.setIconSize(QSize(24,24))
        button.setMaximumSize(240, 30)
        button.setMinimumSize(240, 30)

        layout.addWidget(led)
        layout.addWidget(button)

        return frame

    def _setupMotor(self):
        motor_lay = QHBoxLayout()
        motor_frame = QGroupBox("Motor settings")
        motor_frame.setLayout(motor_lay)

        motor_lay.setContentsMargins(8,16,8,16)

        motor_lay.addWidget(self.set_setpoint_motor())
        motor_lay.addWidget(self.set_readback_motor())
        motor_lay.addWidget(self.set_enbl_status())
        motor_lay.addWidget(self.set_stop_motor())

        return motor_frame

    def set_setpoint_motor(self):
        motor_setpoint_lay = QVBoxLayout()
        motor_setpoint_frame = QFrame()
        motor_setpoint_frame.setLayout(motor_setpoint_lay)
        motor_setpoint_frame.setToolTip("Mirror motor setpoint")

        motor_setpoint_label = QLabel("Setpoint")
        motor_setpoint_label.setStyleSheet("font-weight: bold;")
        motor_setpoint_label.setAlignment(Qt.AlignHCenter)
        motor_setpoint_lay.addWidget(motor_setpoint_label)

        motor_spin = SiriusSpinbox(init_channel=self.mirror.set)
        motor_setpoint_lay.addWidget(motor_spin)

        return motor_setpoint_frame

    def set_readback_motor(self):
        motor_pos_lay = QVBoxLayout()
        motor_pos_frame = QFrame()
        motor_pos_frame.setLayout(motor_pos_lay)
        motor_pos_frame.setToolTip("Mirror motor position (RBV)")

        motor_pos_label = QLabel("Current Pos")
        motor_pos_label.setStyleSheet("font-weight: bold;")
        motor_pos_label.setAlignment(Qt.AlignHCenter)
        motor_pos_lay.addWidget(motor_pos_label)

        motor_pos = PyDMLabel(init_channel=self.mirror.rbv)
        motor_pos.setAlignment(Qt.AlignCenter)
        motor_pos.showUnits = True
        motor_pos_lay.addWidget(motor_pos)

        return motor_pos_frame

    def set_enbl_status(self):
        motor_enbl_lay = QVBoxLayout()
        motor_enbl_lay.setContentsMargins(9,9,9,12)
        motor_enbl_frame = QFrame()
        motor_enbl_frame.setLayout(motor_enbl_lay)
        motor_enbl_frame.setToolTip('Mirror motor enabled status')

        motor_enbl_label = QLabel("Motor Enabled")
        motor_enbl_label.setStyleSheet("font-weight: bold;")
        motor_enbl_label.setAlignment(Qt.AlignHCenter)
        motor_enbl_lay.addWidget(motor_enbl_label)

        motor_enbl_led = SiriusLedState(init_channel=self.mirror.enbl)
        motor_enbl_lay.addWidget(motor_enbl_led)

        return motor_enbl_frame

    def set_stop_motor(self):
        stop_motor_lay = QHBoxLayout()
        stop_motor_frame = QFrame()
        stop_motor_frame.setLayout(stop_motor_lay)

        stop_motor_btn = SiriusPushButton(
            init_channel=self.mirror.stop)
        stop_motor_btn.pressValue = 1
        stop_motor_btn.setText(" STOP")
        stop_motor_btn.setIcon(qta.icon('fa5.stop-circle'))
        stop_motor_btn.setIconSize(QSize(22,22))
        stop_motor_btn.setMaximumSize(80, 30)
        stop_motor_lay.addWidget(stop_motor_btn)

        return stop_motor_frame


class BLTATMirror(QWidget):
    """TATU Mirror Control Window."""

    def __init__(self, mirror, parent=None):
        """."""
        super().__init__(parent=parent)
        self.device = mirror
        self.setWindowTitle('TATU Mirror Control')
        self.setObjectName('IDApp')

        # self.setMaximumSize(640, 340)
        # self.setMinimumSize(700, 400)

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

        self.btn_cfg = QPushButton(
            qta.icon('fa5s.ellipsis-h'), ' Extra settings', self)
        self.btn_cfg.setObjectName('btn')
        self.btn_cfg.setStyleSheet('#btn{icon-size:20px;}')
        connect_window(
            self.btn_cfg,
            BLTATSettingsDialog,
            self,
            device=self.device
        )

        main_lay.addWidget(self.btn_cfg)

    def _setupMirrorCtrl(self):
        grp = QGroupBox('Mirror Control')
        lay = QGridLayout(grp)

        ln = 0
        for direction in DIRECTIONS.values():
            lbl = QLabel('<h3>Status:</h3>')
            limits = direction.get('Limits', dict())
            ch2val = dict()
            for _, pv in limits.items():
                ch2val[pv] = {'value': True, 'comp': 'eq'}

            led = PyDMLedMultiChannel(self, channels2values=ch2val)
            led.setOffColor(SiriusLedState.DarkGreen)

            btn = SiriusPushButton(self, PVTAT)
            to_val = direction['Value']
            btn.pressValue = to_val
            btn.setIcon(qta.icon(direction['Icon']))
            btn.setIconSize(QSize(24, 24))
            btn.setMaximumSize(100, 30)
            btn.setMinimumSize(100, 30)

            lay.addWidget(
                QLabel(f'<h3>Move {direction["Name"]} ({to_val} mm)</h3>'),
                ln, 0, alignment=Qt.AlignRight
            )
            lay.addWidget(btn, ln, 1, alignment=Qt.AlignLeft)
            lay.addWidget(lbl, ln, 2, alignment=Qt.AlignRight)
            lay.addWidget(led, ln, 3, alignment=Qt.AlignLeft)
            ln += 1

        return grp

    def _setupMotorCtrl(self):
        grp = QGroupBox('Motor Control')
        lay = QHBoxLayout(grp)

        qtac = Qt.AlignCenter
        qtal = Qt.AlignLeft

        pos = QGroupBox('Position', grp)
        _lay = QGridLayout(pos)
        _lay.addWidget(QLabel('<h3>SP</h3>'), 0, 0, alignment=qtac)
        _lay.addWidget(QLabel('<h3>Mon</h3>'), 0, 1, alignment=qtac)

        sp = SiriusSpinbox(self, PVTAT)
        rb = SiriusLabel(self, PVTAT+'.RBV')
        stop = SiriusPushButton(self, PVTAT+'.STOP')
        stop.pressValue = 1
        stop.setText(" STOP")
        stop.setIcon(qta.icon('fa5.stop-circle'))

        _lay.addWidget(sp, 1, 0)
        _lay.addWidget(rb, 1, 1)
        _lay.addWidget(stop, 2, 0, 1, 2)

        lay.addWidget(pos)

        servo = QGroupBox('Servo', grp)
        _sp = PyDMStateButton(self, PVTAT+'.CNEN')
        _lay = QGridLayout(servo)
        _lay.addWidget(QLabel('<h3>Enable Control</h3>'), 0, 0, alignment=qtal)
        _lay.addWidget(_sp, 0, 1)

        lay.addWidget(servo)

        return grp


class BLTATSettingsDialog(SiriusDialog):
    """TAT M1 Settings."""

    def __init__(self, parent=None, device='', prefix=''):
        """Init."""
        super().__init__(parent=parent)
        self._prefix = prefix
        self._dev = SiriusPVName(device)
        self.setObjectName('IDApp')
        self.setWindowTitle('TAT M1 - Settings')
        self._setupUi()
        self.setFocus(True)
        self.setFocusPolicy(Qt.StrongFocus)

    def _setupUi(self):
        title = QLabel(
            '<h4>TAT M1 Mirror Settings</h4>', self,
            alignment=Qt.AlignCenter)

        lay = QVBoxLayout(self)
        lay.addWidget(title)

        # self.tabs = QTabWidget(self)
        # self._setup_tabs()

        self.wids = QWidget(self)
        self._setup_wids()

        # lay.addWidget(self.tabs)
        lay.addWidget(self.wids)

        self.setStyleSheet('QLabel{qproperty-alignment: AlignCenter;}')

        # self.setMinimumSize(1000, 600)

    def _setup_wids(self):
        lay = QGridLayout(self.wids)

        self.tab_limits = self._setup_tab_limits()
        lay.addWidget(self.tab_limits, 0, 0)

        self.tab_motion = self._setup_tab_motion()
        lay.addWidget(self.tab_motion, 1, 0)

        self.tab_res = self._setup_tab_res()
        lay.addWidget(self.tab_res, 0, 1)

        self.tab_calib = self._setup_tab_calib()
        lay.addWidget(self.tab_calib, 1, 1)

        self.tab_misc = self._setup_tab_misc()
        lay.addWidget(self.tab_misc, 0, 2, 2, 1)

    def _setup_tab_limits(self):
        wid = QWidget(self)
        lay = QGridLayout(wid)

        hi_lbl = QLabel('<h3>High Limit</h3>')
        hi_u_sp = SiriusSpinbox(self, PV_SP.format('X'))
        hi_u_rb = SiriusLabel(self, PV_RB.format('X'))
        hi_d_sp = SiriusSpinbox(self, PV_SP.format('Y'))
        hi_d_rb = SiriusLabel(self, PV_RB.format('X'))

        lo_lbl = QLabel('<h3>Low Limit</h3>')
        lo_u_sp = SiriusSpinbox(self, PV_SP.format('X'))
        lo_u_rb = SiriusLabel(self, PV_RB.format('X'))
        lo_d_sp = SiriusSpinbox(self, PV_SP.format('Y'))
        lo_d_rb = SiriusLabel(self, PV_RB.format('X'))

        qtal = Qt.AlignLeft
        qtar = Qt.AlignRight

        lay.addWidget(QLabel('<h3>User</h3>'), 0, 1, 1, 2)
        lay.addWidget(QLabel('<h3>Dial</h3>'), 0, 3, 1, 2)
        lay.addWidget(hi_lbl, 1, 0, alignment=qtar)
        lay.addWidget(hi_u_sp, 1, 1, alignment=qtar)
        lay.addWidget(hi_u_rb, 1, 2, alignment=qtal)
        lay.addWidget(hi_d_sp, 1, 3, alignment=qtar)
        lay.addWidget(hi_d_rb, 1, 4, alignment=qtal)

        lay.addWidget(lo_lbl, 2, 0, alignment=qtar)
        lay.addWidget(lo_u_sp, 2, 1, alignment=qtar)
        lay.addWidget(lo_u_rb, 2, 2, alignment=qtal)
        lay.addWidget(lo_d_sp, 2, 3, alignment=qtar)
        lay.addWidget(lo_d_rb, 2, 4, alignment=qtal)

        _wid = QGroupBox('Limits')
        _lay = QGridLayout(_wid)
        _lay.addWidget(wid)
        return _wid

    def _setup_tab_motion(self):
        wid = QWidget(self)
        lay = QGridLayout(wid)

        qtac = Qt.AlignCenter

        lay.addWidget(QLabel('<h3>Normal</h3>'), 0, 1, 1, 1, alignment=qtac)
        lay.addWidget(QLabel('<h3>Backlash</h3>'), 0, 2, 1, 1, alignment=qtac)

        _props = [
            ('Max Velocity (EGU/s)', PVTAT+'.VMAX', ''),
            ('Velocity (EGU/s)', PVTAT+'.VELO', PVTAT+'.BVEL'),
            ('Max Speed (RPS)', PVTAT+'.SMAX', ''),
            ('Speed (RPS)', PVTAT+'.S', PVTAT+'.SBAK'),
            ('Acceleration Time (s)', PVTAT+'.ACCL', PVTAT+'.BACC'),
            ('Backlash Distance (EGU)', PVTAT+'.BDST', ''),
            ('Move Fraction', PVTAT+'.FRAC', ''),
        ]

        ln = 1
        for (prop_lbl, pv_sp, pv_rb) in _props:
            _lbl = QLabel(f'<h3>{prop_lbl}</h3>')
            _sp = SiriusSpinbox(self, pv_sp)
            _rb = QLabel('N/A')
            if pv_rb:
                _rb = SiriusLabel(pv_rb)
            lay.addWidget(_lbl, ln, 0, alignment=Qt.AlignLeft)
            lay.addWidget(_sp, ln, 1, alignment=qtac)
            lay.addWidget(_rb, ln, 2, alignment=qtac)
            ln += 1

        _wid = QGroupBox('Motion-related fields')
        _lay = QGridLayout(_wid)
        _lay.addWidget(wid)
        return _wid

    def _setup_tab_res(self):
        wid = QWidget(self)
        lay = QGridLayout(wid)

        qtac = Qt.AlignCenter

        _props = [
            ('Encoder Step Size (EGU)', PVTAT+'.ERES'),
            ('Readback Step Size (EGU)', PVTAT+'.RRES'),
        ]

        ln = 0
        for (prop_lbl, pv_sp) in _props:
            _lbl = QLabel(f'<h3>{prop_lbl}</h3>')
            _sp = SiriusSpinbox(self, pv_sp)
            lay.addWidget(_lbl, ln, 0, alignment=Qt.AlignLeft)
            lay.addWidget(_sp, ln, 1, alignment=qtac)
            ln += 1

        _props = [
            ('Use Encoder If Present', PVTAT+'.UEIP'),
            ('Use RDBL Link If Present', PVTAT+'.URIP'),
        ]

        for (prop_lbl, pv_sp) in _props:
            _lbl = QLabel(f'<h3>{prop_lbl}</h3>')
            _sp = PyDMStateButton(self, pv_sp)
            lay.addWidget(_lbl, ln, 0, alignment=Qt.AlignLeft)
            lay.addWidget(_sp, ln, 1, alignment=qtac)
            ln += 1

        _wid = QGroupBox('Resolution')
        _lay = QGridLayout(_wid)
        _lay.addWidget(wid)
        return _wid

    def _setup_tab_calib(self):
        wid = QWidget(self)
        lay = QVBoxLayout(wid)

        _props = [
            ('User Direction', PVTAT+'.DIR'),
            ('User Offset (EGU)', PVTAT+'.OFF'),
        ]

        direc = QGroupBox('')
        _lay = QGridLayout(direc)

        ln = 0
        _lbl = QLabel(f'<h3>{_props[0][0]}</h3>')
        _sp = SiriusEnumComboBox(self, _props[0][1])
        _lay.addWidget(_lbl, ln, 0, alignment=Qt.AlignLeft)
        _lay.addWidget(_sp, ln, 1, alignment=Qt.AlignRight)

        ln = 1
        _lbl = QLabel(f'<h3>{_props[1][0]}</h3>')
        _sp = SiriusSpinbox(self, _props[1][1])
        _lay.addWidget(_lbl, ln, 0, alignment=Qt.AlignLeft)
        _lay.addWidget(_sp, ln, 1, alignment=Qt.AlignRight)

        lay.addWidget(direc)

        setuse_switch = QGroupBox('')
        _lay = QHBoxLayout(setuse_switch)
        _lay.addWidget(QLabel('<h3>Set/Use Switch</h3>'))
        _lay.addWidget(QLineEdit(parent=wid))
        _lay.addWidget(QPushButton(parent=wid, text='SET'))

        lay.addWidget(setuse_switch)

        homing = QGroupBox('')
        _lay = QHBoxLayout(homing)
        _lay.addWidget(QLabel('<h3>Homing</h3>'), alignment=Qt.AlignLeft)
        _lay.addWidget(
            QPushButton(
                parent=wid,
                text=' Start Homing',
                icon=qta.icon('fa5s.home')
            ),
            alignment=Qt.AlignRight
        )

        lay.addWidget(homing)

        _wid = QGroupBox('Calibration')
        _lay = QGridLayout(_wid)
        _lay.addWidget(wid)
        return _wid

    # def _setup_tab_servo(self):
    #     wid = QWidget(self)
    #     lay = QGridLayout(wid)

    #     _props = [
    #         ('Enable Control', PVTAT+'.CNEN'),
    #     ]

    #     ln = 0
    #     for (prop_lbl, pv_sp) in _props:
    #         _lbl = QLabel(f'<h3>{prop_lbl}</h3>')
    #         _sp = PyDMStateButton(self, pv_sp)
    #         lay.addWidget(_lbl, ln, 0, alignment=Qt.AlignLeft)
    #         lay.addWidget(_sp, ln, 1, alignment=Qt.AlignRight)

    #     _wid = QGroupBox('Servo fields')
    #     _lay = QGridLayout(_wid)
    #     _lay.addWidget(wid)
    #     return _wid

    def _setup_tab_misc(self):
        wid = QWidget(self)
        lay = QGridLayout(wid)

        qtal = Qt.AlignLeft

        _props = [
            ('Display Precision', 'PREC', (SiriusSpinbox, SiriusLabel)),
            ('Engineering Units', 'EGU', (SiriusSpinbox, SiriusLabel)),
            ('Code Version', 'VERS', (SiriusLabel, )),
            ('Card Number', 'CERD', (SiriusLabel, )),
            ('Startup Commands', 'INIT', (SiriusSpinbox, SiriusLabel)),
            ('Pre-move Commands', 'PREM', (SiriusSpinbox, SiriusLabel)),
            ('Post-move Commands', 'POST', (SiriusSpinbox, SiriusLabel)),
            ('Soft Ch. Position Lock', 'LOCK', (SiriusEnumComboBox, SiriusLabel)),
            ('New Target Monitor (NTM)', 'NTM', (SiriusEnumComboBox, SiriusLabel)),
            ('NTM Deadband Factor', 'NTMF', (SiriusSpinbox, SiriusLabel)),
        ]

        for ln, (prop_lbl, prop_suffix, wids) in enumerate(_props):
            lbl = QLabel(f'<h3>{prop_lbl}</h3>')
            lay.addWidget(lbl, ln, 0, alignment=qtal)
            if len(wids) == 1:
                lay.addWidget(wids[0](self, prop_suffix), ln, 1, 1, 2)
            else:
                for k, _wid in enumerate(wids):
                    lay.addWidget(_wid(self, prop_suffix), ln, k + 1)

        _wid = QGroupBox('Miscellaneous')
        _lay = QGridLayout(_wid)
        _lay.addWidget(wid)
        return _wid