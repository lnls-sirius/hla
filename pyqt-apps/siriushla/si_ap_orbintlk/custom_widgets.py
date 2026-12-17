"""BPM Interlock Buttons."""

import time as _time
from copy import deepcopy

import numpy as _np
import qtawesome as qta
from pydm.widgets.base import PyDMWidget
from qtpy.QtCore import QSize, Qt, QTimer, Signal, Slot
from qtpy.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy as QSzPlcy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from siriuspy.devices import HLOrbitInterlock
from siriuspy.clientconfigdb import ConfigDBClient

from ..as_ap_configdb import LoadConfigDialog
from ..common.epics.task import (
    EpicsChecker,
    EpicsConnector,
    EpicsSetter,
    EpicsWait,
)
from ..widgets import (
    QLed,
    SelectionMatrixWidget,
    SiriusConnectionSignal,
    SiriusLabel,
    SiriusLedState,
)
from ..widgets.dialog import ProgressDialog, ReportDialog
from .base import BaseObject


class RefOrbComboBox(QComboBox):
    """Reference Orbit Selection ComboBox."""

    refOrbChanged = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setSizePolicy(QSzPlcy.Expanding, QSzPlcy.Preferred)
        self.setMaxVisibleItems(10)
        self._choose_reforb = [
            'Zero', 'bba_orb', 'ref_orb', 'other...']
        for item in self._choose_reforb:
            self.addItem(item)
        self.setCurrentText('bba_orb')
        self.activated.connect(self._add_reforb_entry)

    @Slot(int)
    def _add_reforb_entry(self, index):
        text = self.itemText(index)
        if not text.startswith('other'):
            self.refOrbChanged.emit(text)
            return
        win = LoadConfigDialog('si_orbit', self)
        confname, status = win.exec_()
        if not status:
            self.setCurrentIndex(0)
            return
        self.insertItem(index, confname)
        self.setCurrentIndex(index)
        self.refOrbChanged.emit(confname)


class _BPMSelectionWidget(BaseObject, SelectionMatrixWidget):
    """BPM Base Selection Widget."""

    def __init__(
            self, parent=None, title='', propty='', prefix='', **kwargs):
        """Init."""
        BaseObject.__init__(self, prefix)

        self.propty = propty

        SelectionMatrixWidget.__init__(
            self, parent=parent, title=title, **kwargs)

    def sizeHint(self):
        """Return the base size of the widget."""
        return QSize(500, 1200)

    def get_headers(self):
        nicks = self.BPM_NICKNAMES
        top_headers = sorted({nick[2:] for nick in nicks})
        top_headers = top_headers[-2:] + top_headers[:-2]
        side_headers = sorted({nick[:2] for nick in nicks})
        side_headers.append(side_headers[0])
        return top_headers, side_headers

    def get_widgets(self):
        widgets = list()
        sz_polc = QSzPlcy(QSzPlcy.Fixed, QSzPlcy.Fixed)
        for idx, nick in enumerate(self.BPM_NICKNAMES):
            wid = QWidget(self.parent())
            tooltip = '{0}; Pos = {1:5.1f} m'.format(
                nick, self.BPM_POS[idx])
            if self.propty:
                item = SiriusLedState(self)
                item.setParent(wid)
                item.setSizePolicy(sz_polc)
                item.setToolTip(tooltip)
            else:
                item = QCheckBox(self)
                item.setSizePolicy(sz_polc)
            hbl = QHBoxLayout(wid)
            hbl.setContentsMargins(0, 0, 0, 0)
            hbl.addWidget(item)
            widgets.append(wid)
        return widgets

    def get_positions(self):
        top_headers, _ = self.headers
        positions = list()
        for idx, nick in enumerate(self.BPM_NICKNAMES):
            i = (idx + 1) // len(top_headers)
            j = top_headers.index(nick[2:])
            positions.append((i, j))
        return positions


class BPMIntlkEnblWidget(_BPMSelectionWidget, PyDMWidget):
    """BPM Orbit Interlock Enable Widget."""

    def __init__(self, parent=None, propty='', title='', prefix=''):
        """Init."""
        _BPMSelectionWidget.__init__(
            self, parent=parent, propty=propty, title=title, prefix=prefix)

        address = self.hlprefix.substitute(prefix=self.prefix, propty=propty)
        PyDMWidget.__init__(self, init_channel=address.replace('-SP', '-RB'))

        # initialize auxiliary attributes
        self.propty = propty

        # create channels
        self.pv_sel = SiriusConnectionSignal(address)

        self.setObjectName('SIApp')
        self.setStyleSheet('#SIApp{min-width: 27em; max-width: 27em;}')

        # connect signals and slots
        self.applyChangesClicked.connect(self.send_value)

    def send_value(self):
        """Send new value."""
        val = self.pv_sel.getvalue()
        if val is None:
            return
        for idx, wid in enumerate(self.widgets):
            led = wid.findChild(QLed)
            if led.isSelected():
                val[idx] = int(not led.state)
                led.setSelected(False)
        self.pv_sel.send_value_signal[_np.ndarray].emit(val)

    def value_changed(self, new_val):
        if not isinstance(new_val, _np.ndarray):
            return
        super(BPMIntlkEnblWidget, self).value_changed(new_val)
        for i, wid in enumerate(self.widgets):
            led = wid.findChild(QLed)
            led.state = self.value[i]
        self.adjustSize()
        parent = self.parent()
        while parent is not None:
            parent.adjustSize()
            if isinstance(parent, QDialog):
                break
            parent = parent.parent()

    def connection_changed(self, new_conn):
        super(BPMIntlkEnblWidget, self).connection_changed(new_conn)
        for wid in self.widgets:
            led = wid.findChild(QLed)
            led.setEnabled(new_conn)


class BPMIntlkMinSumLimitsWidget(BaseObject, QWidget):
    """BPM Orbit Interlock Limit Setpoint Widget."""

    def __init__(self, parent=None, prefix=''):
        """Init."""
        BaseObject.__init__(self, prefix)
        QWidget.__init__(self, parent)

        self.lim_sp = ['MinSumLim-SP', ]
        self.title = 'Min.Sum. Thresholds'

        self._create_pvs('SlowSumRaw-Mon')
        self._summon = _np.zeros(len(self.BPM_NAMES), dtype=float)

        self.lim_pvs = {
            p: SiriusConnectionSignal(self.hlprefix.substitute(propty=p))
            for p in self.lim_sp
        }

        # initialize super
        self.setObjectName('SIApp')

        self._setupUi()
        self.setFocusPolicy(Qt.StrongFocus)

    def _setupUi(self):
        title = QLabel(self.title, self, alignment=Qt.AlignCenter)
        title.setStyleSheet("font-weight: bold;")
        title.setSizePolicy(QSzPlcy.Preferred, QSzPlcy.Maximum)

        # limit setpoints
        self._wid_lims = QGroupBox('Select Thresholds: ')
        lay_lims = QGridLayout(self._wid_lims)
        lay_lims.setAlignment(Qt.AlignTop)

        row = 0

        text = '\nThresholds must be set in FAcq rate counts,\n'\
            'considering polynomial calibration disabled.\n'\
            'Here we make available you to read Sum-Mon\n'\
            'values, in Monit rate counts, and convert them\n'\
            'to orbit interlock counts using Monit/FAcq\n'\
            'ratio. You can also apply a scale factor to the\n'\
            'values read.\n\n'
        self._label_help = QLabel(text, self)
        lay_lims.addWidget(self._label_help, row, 0, 1, 2)

        row += 1
        self._pb_get = QPushButton('Get current Sum-Mon', self)
        self._pb_get.released.connect(self._get_new_sum)
        lay_lims.addWidget(self._pb_get, row, 0, 1, 2)
        row += 1
        self._label_getsts = QLabel('\n', self)
        lay_lims.addWidget(self._label_getsts, row, 0, 1, 2)

        row += 1
        self._label_scl = QLabel('Scale: ', self)
        lay_lims.addWidget(self._label_scl, row, 0)
        self._spin_scl = QDoubleSpinBox(self)
        self._spin_scl.setDecimals(2)
        self._spin_scl.setValue(1.00)
        self._spin_scl.setMinimum(-100.00)
        self._spin_scl.setMaximum(+100.00)
        lay_lims.addWidget(self._spin_scl, row, 1)

        # BPM selection
        groupsel = QGroupBox('Select BPMs:')
        groupsel.setObjectName('groupsel')
        groupsel.setStyleSheet(
            '#groupsel{min-width: 27em; max-width: 27em;}')
        self._bpm_sel = _BPMSelectionWidget(
            self, show_toggle_all_false=False,
            toggle_all_true_text='Select All', prefix=self.prefix)
        lay_groupsel = QGridLayout(groupsel)
        lay_groupsel.addWidget(self._bpm_sel)

        # connect signals and slots
        self._bpm_sel.applyChangesClicked.connect(self.send_value)

        lay = QGridLayout(self)
        lay.addWidget(title, 0, 0, 1, 2)
        lay.addWidget(self._wid_lims, 1, 0)
        lay.addWidget(groupsel, 1, 1)

    def _set_ref_orb(self, text):
        self._reforb = dict()
        if text.lower() == 'zero':
            self._reforb['x'] = _np.zeros(len(self.BPM_NAMES), dtype=float)
            self._reforb['y'] = _np.zeros(len(self.BPM_NAMES), dtype=float)
        else:
            data = self.get_ref_orb(text)
            self._reforb['x'] = data['x']
            self._reforb['y'] = data['y']

    def _get_new_sum(self):
        self._summon = _np.array(
            self._get_values('SlowSumRaw-Mon'), dtype=float)
        text = 'Read at ' + _time.strftime(
            '%d/%m/%Y %H:%M:%S\n', _time.localtime(_time.time()))
        self._label_getsts.setText(text)

    def send_value(self):
        """Send new value."""
        idxsel = list()
        for idx, wid in enumerate(self._bpm_sel.widgets):
            check = wid.findChild(QCheckBox)
            if check.isChecked():
                idxsel.append(idx)
                check.setChecked(False)
        idxsel = _np.array(idxsel, dtype=int)
        if not idxsel.size:
            return

        sumintlk = self._summon * self.monitsum2intlksum_factor
        allvals = self.lim_pvs[self.lim_sp[0]].getvalue().astype(_np.int_)
        allvals[idxsel] = self._spin_scl.value() * sumintlk[idxsel]
        allvals[idxsel] = self.calc_intlk_metric(
            allvals, operation='min')[idxsel]
        values = [allvals, ]
        pvs = [self.hlprefix.substitute(propty=self.lim_sp[0]), ]

        delays = [0.0, ] * len(pvs)

        self._items_success = list()
        self._items_fail = list()
        conn = EpicsConnector(pvs, parent=self)
        task_set = EpicsSetter(pvs, values, delays, parent=self)
        task_sleep = EpicsWait([None, ]*10, wait_time=2.0, parent=self)
        task_check = EpicsChecker(pvs, values, delays, parent=self)
        task_check.itemChecked.connect(self._check_status)

        dlg = ProgressDialog(
            ['Connecting...', 'Setting...', 'Waiting...', 'Checking...'],
            [conn, task_set, task_sleep, task_check], parent=self)
        ret = dlg.exec_()
        if ret == dlg.Rejected:
            return

        if self._items_fail:
            report = ReportDialog(self._items_fail, self)
            report.exec_()
            return

    @Slot(str, bool)
    def _check_status(self, item, status):
        if status:
            self._items_success.append((item, True))
        else:
            self._items_fail.append(item)


class BPMIntlkPosAngLimitsWidget(BaseObject, QWidget):
    """BPM Orbit Interlock Limit Setpoint Widget."""

    def __init__(self, parent=None, prefix=''):
        """Init."""
        BaseObject.__init__(self, prefix)
        QWidget.__init__(self, parent)

        self._reforb = 'bba_orb'

        # initialize super
        self.setObjectName('SIApp')

        self.device = HLOrbitInterlock()
        self.device.wait_for_connection(timeout=5.0)  # s
        if not self.device.connected:
            QMessageBox.warning(
                parent,
                'Connection Error',
                'Could not connect to HLOrbitInterlock device.'
            )
            QTimer.singleShot(0, self._self_destruct)
            return
        self.enbl_signal = SiriusConnectionSignal(
            "SI-Glob:AP-OrbIntlk:Enable-Sts"
        )

        self._setupui()
        self.setFocusPolicy(Qt.StrongFocus)

    def _setupui(self):
        self.lay = QVBoxLayout(self)
        title = QLabel(
            'BPM Orbit Interlock - Limits Setup',
            parent=self,
            alignment=Qt.AlignCenter
        )
        title.setStyleSheet("font-weight: bold;")

        self.lay.addWidget(title)
        body = QWidget(self)
        lay = QGridLayout(body)

        tablegp = QGroupBox('Limits Table', parent=self)
        _lay = QHBoxLayout(tablegp)
        self.limits_table = _PosAngLimitsTableWidget(
            self.device.get_standard_interlock_limits_definitions(),
            parent=self,
        )
        _lay.addWidget(self.limits_table, alignment=Qt.AlignCenter)
        lay.addWidget(tablegp, 0, 0, 1, 2)

        ctrlgp = self._setup_control_wid()
        lay.addWidget(ctrlgp)

        self.lay.addWidget(body)

    def _setup_control_wid(self):
        wid = QGroupBox('Limits Control', self)
        lay = QHBoxLayout(wid)

        reforbgp = QGroupBox('', self)
        _lay = QHBoxLayout(reforbgp)
        _lay.addWidget(QLabel('Select Ref. Orb.:'))
        self.reforbcb = RefOrbComboBox(self)
        self.reforbcb.setCurrentText(self._reforb)
        self.reforbcb.refOrbChanged.connect(self._update_reforb)
        _lay.addWidget(self.reforbcb)

        lay.addWidget(reforbgp)

        self.applygp = QGroupBox('', self)
        _lay = QHBoxLayout(self.applygp)
        self.btn_apply = QPushButton(self)
        self.btn_apply.setText(' Apply Limits')
        self.btn_apply.setIcon(qta.icon('fa5s.hammer'))
        self.btn_apply.clicked.connect(self._apply_limits)
        self.enbl_signal.new_value_signal[int].connect(
            self._handle_apply
        )
        self._handle_apply(self.enbl_signal.value)

        self.btn_apply.setAutoDefault(False)
        self.btn_apply.setDefault(False)

        _lay.addWidget(self.btn_apply)

        lay.addWidget(self.applygp)

        return wid

    def _update_reforb(self, value):
        self._reforb = str(value)

    def _handle_apply(self, value):
        enbl = not bool(value)
        self.btn_apply.setEnabled(enbl)
        if enbl:
            self.btn_apply.setToolTip("")
            self.applygp.unsetCursor()
        else:
            self.btn_apply.setToolTip(
                "Action denied: Orbit Interlock is enabled."
                "\nDisable it before setting new limits."
            )
            self.applygp.setCursor(Qt.ForbiddenCursor)

    def _apply_limits(self):
        hlorbintlk = self.device

        refx = _np.zeros(160, dtype=float)
        refy = refx.copy()

        clt = ConfigDBClient(config_type='si_orbit')
        conf = self._reforb
        if conf.lower() != 'zero':
            reforb = clt.get_config_value(conf)
            refx, refy = reforb['x'], reforb['y']

        limits = self.limits_table.get_data()

        hlorbintlk.set_interlock_limits(
            refx=refx,
            refy=refy,
            limits=limits,
        )


class _PosAngLimitsTableWidget(QWidget):
    """Orbit Interlock Limits Table."""

    COLS = [
        'Sector',
        'Pos X  [\u03BCm]',  # \u03BC == "mu"
        'Pos Y  [\u03BCm]',
        'Ang X  [\u03BCrad]',
        'Ang Y  [\u03BCrad]',
    ]
    KEYS = ['psx', 'psy', 'agx', 'agy']
    DEF_LIM = 1000
    MAX_LIM = 10_000
    MIN_LIM = 0
    SECTORS = tuple(
        f'{i:02d}' + (
            "SB" if i % 2 == 0 else
            "SA" if i % 4 == 1 else
            "SP"
        )
        for i in range(1, 20 + 1)
    )

    def __init__(self, initial_data=None, parent=None):
        super().__init__(parent)
        self._setupui()
        self._default_data = None
        if initial_data:
            self._default_data = deepcopy(initial_data)
            self.set_data(initial_data)
        self._sync_combobox()
        self.setMinimumSize(600, 400)
        self.setMaximumSize(600, 400)

    def _setupui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, len(self.COLS), self)
        self.table.setHorizontalHeaderLabels(self.COLS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)

        btn_lay = QHBoxLayout()

        self.cb_sector = QComboBox(self)
        self.cb_sector.setMinimumWidth(90)

        self.btn_add = QPushButton('+ Add', self)
        self.btn_del = QPushButton('- Remove Selected', self)
        self.btn_rst = QPushButton('Restore defaults', self)

        self.btn_add.clicked.connect(self._on_add_clicked)
        self.btn_del.clicked.connect(self.remove_selected_rows)
        self.btn_rst.clicked.connect(self.restore_defaults)

        for btn in (self.btn_add, self.btn_del, self.btn_rst):
            btn.setAutoDefault(False)
            btn.setDefault(False)

        add_wid = QGroupBox()
        _lay = QHBoxLayout(add_wid)
        _lay.addWidget(self.btn_add)
        _lay.addWidget(QLabel('sector:'))
        _lay.addWidget(self.cb_sector)

        btn_lay.addWidget(add_wid)
        btn_lay.addStretch()
        btn_lay.addWidget(self.btn_del)
        btn_lay.addWidget(self.btn_rst)

        lay.addWidget(self.table)
        lay.addLayout(btn_lay)

    def _get_used_keys(self):
        """."""
        used = set()
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item:
                used.add(item.text().strip())
        return used

    def _sync_combobox(self):
        """."""
        used = self._get_used_keys()
        available = [sec for sec in self.SECTORS if sec not in used]

        self.cb_sector.clear()
        self.cb_sector.addItems(available)

        has_available = len(available) > 0
        self.cb_sector.setEnabled(has_available)
        self.btn_add.setEnabled(has_available)

    def _create_spinbox(self, value=DEF_LIM):
        """."""
        sb = QSpinBox(self)  # (int ?)
        sb.setRange(self.MIN_LIM, self.MAX_LIM)
        sb.setSingleStep(50)
        sb.setValue(int(value))
        sb.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        sb.setFocusPolicy(Qt.ClickFocus)
        sb.wheelEvent = lambda event: event.ignore()
        return sb

    def _on_add_clicked(self):
        """."""
        key = self.cb_sector.currentText()
        if key:
            self.add_row(key_name=key)

    def add_row(self, key_name='', values=None):
        """."""
        if key_name not in self.SECTORS:
            return

        used_keys = self._get_used_keys()
        if key_name in used_keys:
            return

        if values is None:
            values = {key: self.DEF_LIM for key in self.KEYS}

        row = 0
        for _key in sorted(list(used_keys), key=lambda x: int(x[:2])):
            if int(key_name[:2]) > int(_key[:2]):
                row += 1
            else:
                break
        self.table.insertRow(row)

        key_item = QTableWidgetItem(str(key_name))
        key_item.setTextAlignment(Qt.AlignCenter)
        key_item.setFlags(key_item.flags() & ~Qt.ItemIsEditable)
        self.table.setItem(row, 0, key_item)

        for col_idx, dict_key in enumerate(self.KEYS, start=1):
            val = values.get(dict_key, 0.0)
            self.table.setCellWidget(row, col_idx, self._create_spinbox(val))

        self._sync_combobox()

    def remove_selected_rows(self):
        """."""
        selected_rows = sorted(
            {idx.row() for idx in self.table.selectedIndexes()},
            reverse=True
        )
        if not selected_rows:
            return
        for row in selected_rows:
            self.table.removeRow(row)

        self._sync_combobox()

    def restore_defaults(self):
        self.set_data(self._default_data)

    def set_data(self, data_dict):
        """."""
        self.table.setRowCount(0)
        if not data_dict:
            return
        if not isinstance(data_dict, dict):
            return
        for key in data_dict.keys():
            self.add_row(key, data_dict[key])
        self._sync_combobox()

    def get_data(self):
        """."""
        result = {}
        for row in range(self.table.rowCount()):
            key = self.table.item(row, 0).text().strip()
            row_vals = {}
            for col_idx, dict_key in enumerate(self.KEYS, start=1):
                spinbox = self.table.cellWidget(row, col_idx)
                row_vals[dict_key] = spinbox.value()
            result[key] = row_vals
        return result


class MonitoredDevicesDialog(BaseObject, QDialog):
    """Monitored Devices Detail Dialog."""

    def __init__(self, parent=None, prefix='', propty=''):
        """Init."""
        BaseObject.__init__(self, prefix)
        QWidget.__init__(self, parent)
        title = 'Monitored Devices'
        self.setObjectName('SIApp')
        self.setWindowTitle(title)

        self._desc = QLabel('<h4>'+title+'</h4>')
        self._desc.setSizePolicy(QSzPlcy.Preferred, QSzPlcy.Maximum)
        self._label = SiriusLabel(
            self, self.hlprefix.substitute(propty=propty))
        self._label.displayFormat = SiriusLabel.DisplayFormat.String

        scarea = QScrollArea(self)
        scarea.setStyleSheet(
            '.QScrollArea{min-height: 30em;}')
        scarea.setSizeAdjustPolicy(scarea.AdjustToContents)
        scarea.setWidgetResizable(True)

        scr_ar_wid = QWidget()
        scr_ar_wid.setObjectName('scrollarea')
        scr_ar_wid.setStyleSheet(
            '#scrollarea {background-color: transparent;}')
        gdl = QGridLayout(scr_ar_wid)
        gdl.addWidget(self._desc)
        gdl.addWidget(self._label)
        scarea.setWidget(scr_ar_wid)

        lay = QVBoxLayout(self)
        lay.addWidget(scarea)
