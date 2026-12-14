"""Cryogenic Load Leveler advanced details."""

from qtpy.QtCore import Qt
from qtpy.QtWidgets import QGridLayout, QGroupBox, QLabel, \
    QVBoxLayout, QWidget

from ...widgets import SiriusDialog, SiriusLabel, SiriusLineEdit, \
    PyDMStateButton, SiriusLedState
from ..custom_widgets import RFTitleFrame
from ..util import DEFAULT_STYLESHEET, SEC_2_CHANNELS


class CryoLoadLevelerDetails(SiriusDialog):
    """Cryogenic Load Leveler advanced details."""

    def __init__(self, parent=None, prefix='', section='', system=''):
        """Init."""
        super().__init__(parent)
        self.prefix = prefix
        self.prefix += ('-' if prefix and not prefix.endswith('-') else '')
        self.section = section
        self.system = system
        self.chs = SEC_2_CHANNELS[self.section]
        self.setObjectName(self.section+'App')
        self.title = 'Cryogenic Load Leveler Details'
        self.title += (f' - {self.system}' if self.section == 'SI' else '')
        self.setWindowTitle(self.title)
        if self.section == 'SI':
            self.syst_dict = self.chs['CryoLoadLeveler'][self.system]
        self._setupUi()

    def _setupUi(self):
        self.setStyleSheet(DEFAULT_STYLESHEET)
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignTop)

        title_frame = RFTitleFrame(self, self.system)
        lay_title = QVBoxLayout(title_frame)
        lay_title.addWidget(QLabel(
            f'<h4>{self.title}</h4>', alignment=Qt.AlignCenter))

        wid_controls = QWidget(self)
        wid_controls.setLayout(self._setupControlLayout(self.syst_dict))

        lay.addWidget(title_frame)
        lay.addWidget(wid_controls)

    def _setupControlLayout(self, chs_dict):
        main_lay = QVBoxLayout()
        main_lay.setAlignment(Qt.AlignTop)
        main_lay.setSpacing(9)

        gbox_ctrl = QGroupBox('CLL Control')
        lay_control = QGridLayout()
        gbox_ctrl.setLayout(lay_control)

        gbox_enable = QGroupBox('CLL Auto Enable Control')
        lay_autoen = QGridLayout()
        gbox_enable.setLayout(lay_autoen)

        enable_lbl = QLabel('<h4>Enable Control</h4>',
                            alignment=Qt.AlignCenter)
        enable_btn = PyDMStateButton(self,
                                     init_channel=self.prefix+chs_dict['Auto Enable']+'-Sel')
        enable_sts = SiriusLedState(self,
                                    init_channel=self.prefix+chs_dict['Auto Enable']+'-Sts')

        lay_autoen.addWidget(enable_lbl, 0, 0, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(enable_btn, 0, 1, alignment=Qt.AlignCenter)
        lay_autoen.addWidget(enable_sts, 0, 2, alignment=Qt.AlignCenter)

        sp_col = 1
        sp_col_lbl = QLabel('<h4>SP</h4>', alignment=Qt.AlignCenter)
        lay_control.addWidget(sp_col_lbl, 0, sp_col, alignment=Qt.AlignCenter)

        rb_col = 2
        rb_col_lbl = QLabel('<h4>RB</h4>', alignment=Qt.AlignCenter)
        lay_control.addWidget(rb_col_lbl, 0, rb_col, alignment=Qt.AlignCenter)

        mon_col = 3
        mon_col_lbl = QLabel('<h4>Mon</h4>', alignment=Qt.AlignCenter)
        lay_control.addWidget(mon_col_lbl, 0, mon_col, alignment=Qt.AlignCenter)

        total_power_lbl = QLabel('<h4>Total Power Control</h4>',
                                alignment=Qt.AlignCenter)
        total_pwr_sp = SiriusLineEdit(self,
                                      init_channel=self.prefix+chs_dict['Total Power']+'-SP')
        total_pwr_rb = SiriusLabel(self,
                                   init_channel=self.prefix+chs_dict['Total Power']+'-RB')
        total_pwr_mon = SiriusLabel(self,
                                    init_channel=self.prefix+chs_dict['Total Power']+'-Mon')

        lay_control.addWidget(total_power_lbl, 1, 0, alignment=Qt.AlignCenter)
        lay_control.addWidget(total_pwr_sp, 1, sp_col, alignment=Qt.AlignCenter)
        lay_control.addWidget(total_pwr_rb, 1, rb_col, alignment=Qt.AlignCenter)
        lay_control.addWidget(total_pwr_mon, 1, mon_col, alignment=Qt.AlignCenter)

        deadband_pwr_lbl = QLabel('<h4>Deadband</h4>', alignment=Qt.AlignCenter)
        deadband_pwr_sp = SiriusLineEdit(self,
                                        init_channel=self.prefix+chs_dict['Deadband']+'-SP')
        deadband_pwr_rb = SiriusLabel(self,
                                      init_channel=self.prefix+chs_dict['Deadband']+'-RB')

        lay_control.addWidget(deadband_pwr_lbl, 2, 0, alignment=Qt.AlignCenter)
        lay_control.addWidget(deadband_pwr_sp, 2, sp_col, alignment=Qt.AlignCenter)
        lay_control.addWidget(deadband_pwr_rb, 2, rb_col, alignment=Qt.AlignCenter)

        heater_lbl = QLabel('<h4>Heater Power</h4>', alignment=Qt.AlignCenter)
        heater_sp = SiriusLineEdit(self,
                                  init_channel=self.prefix+chs_dict['Heater Power SP'])
        heater_mon = SiriusLabel(self,
                                 init_channel=self.prefix+chs_dict['Heater Power Mon'])

        lay_control.addWidget(heater_lbl, 3, 0, alignment=Qt.AlignCenter)
        lay_control.addWidget(heater_sp, 3, sp_col, alignment=Qt.AlignCenter)
        lay_control.addWidget(heater_mon, 3, mon_col, alignment=Qt.AlignCenter)

        cav_pwr_lbl = QLabel('<h4>Power Dissipated</h4>')
        cav_pwr_mon = SiriusLabel(self,
                                  init_channel=self.prefix+chs_dict['Cavity Power'])

        lay_control.addWidget(cav_pwr_lbl, 4, 0, alignment=Qt.AlignCenter)
        lay_control.addWidget(cav_pwr_mon, 4, mon_col, alignment=Qt.AlignCenter)

        main_lay.addWidget(gbox_enable)
        main_lay.addWidget(gbox_ctrl)

        return main_lay
