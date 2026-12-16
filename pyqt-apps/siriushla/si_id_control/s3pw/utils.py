"""."""

import json

from enum import IntEnum


class GraphStyle(IntEnum):
    """Style of the line connecting the data points.

    Must be a value from the Qt::PenStyle enum
    (see http://doc.qt.io/qt-5/qt.html#PenStyle-enum).
    """

    NoLine = 0
    Solid = 1
    Dash = 2
    Dot = 3
    DashDot = 4
    DashDotDot = 5
    CustomDash = 6


MAIN_CONTROL_PVS = {
    "PS CenCoil": {
        "Name": "PSCenCoil",
        "Current": "PSCenCoilCurrent-Mon",
        "PwrState": "PSCenCoilPwrState-Sts",
        "OpMode": "PSCenCoilOpMode-Sts",
        "Interlocks": {
            "Soft": "PSCenCoilIntlkSoft-Mon",
            "Hard": "PSCenCoilIntlkHard-Mon",
        },
        "Reset": "PSCenCoilReset-Cmd",
        "icon": "mdi.autorenew",
    },
    "PS LatCoil": {
        "Name": "PSLatCoil",
        "Current": "PSLatCoilCurrent-Mon",
        "PwrState": "PSLatCoilPwrState-Sts",
        "OpMode": "PSLatCoilOpMode-Sts",
        "Interlocks": {
            "Soft": "PSLatCoilIntlkSoft-Mon",
            "Hard": "PSLatCoilIntlkHard-Mon",
        },
        "Reset": "PSLatCoilReset-Cmd",
        "icon": "mdi.autorenew",
    },
}

CORR_PVS = {
    "PS CenCoil": {"Name": "PSCenCoil", "Current": "PSCenCoilCurrent-Mon"},
    "PS LatCoil": {"Name": "PSLatCoil", "Current": "PSLatCoilCurrent-Mon"},
}

LATERAL_COIL_D = {
    "name": "Lateral Coil (DS)",
    "dstl6": {
        "channel": "DSTL6_LatCoilTemp-Mon",
        "name": "Lateral Coil (DST-L6)",
        "color": "red",
        "lineStyle": GraphStyle.Dot,
    },
    "dsbl1": {
        "channel": "DSBL1_LatCoilTemp-Mon",
        "name": "Lateral Coil (DSB-L1)",
        "color": "red",
        "lineStyle": GraphStyle.Solid,
    },
    "ds": {
        "channel": "DS_LatChamberTemp-Mon",
        "name": "Lateral Chamber (DS)",
        "color": "red",
        "lineStyle": GraphStyle.Dash,
    },
}

LATERAL_COIL_U = {
    "name": "Lateral Coil (US)",
    "ustl2": {
        "channel": "USTL2_LatCoilTemp-Mon",
        "name": "Lateral Coil (UST-L2)",
        "color": "green",
        "lineStyle": GraphStyle.Dot,
    },
    "usbl5": {
        "channel": "USBL5_LatCoilTemp-Mon",
        "name": "Lateral Coil (USB-L5)",
        "color": "green",
        "lineStyle": GraphStyle.Solid,
    },
    "us": {
        "channel": "US_LatChamberTemp-Mon",
        "name": "Lateral Chamber (US)",
        "color": "green",
        "lineStyle": GraphStyle.Dash,
    },
}

CENTRAL_COIL = {
    "name": "Central Coil",
    "tc2": {
        "channel": "TC2_CenCoilTemp-Mon",
        "name": "Central Coil (T-C2)",
        "color": "blue",
        "lineStyle": GraphStyle.Dot,
    },
    "bc3": {
        "channel": "BC3_CenCoilTemp-Mon",
        "name": "Central Coil (B-C3)",
        "color": "blue",
        "lineStyle": GraphStyle.Solid,
    },
    "cenchamber": {
        "channel": "CenChamberTemp-Mon",
        "name": "Central Chamber",
        "color": "blue",
        "lineStyle": GraphStyle.Dash,
    },
}

QUENCH_PVS = {
    "Connected ADC QDS P": "QDSPADCConnectedTs-Mon",
    "Disconnected ADC QDS P": "QDSPADCDisconnectedTs-Mon",
    "QDS P On": "QDSPOnTs-Mon",
    "QDS P Off": "QDSPOffTs-Mon",
    "Connected ADC QDS R": "QDSRADCConnectedTs-Mon",
    "Disconnected ADC QDS R": "QDSRADCDisconnectedTs-Mon",
    "QDS R On": "QDSROnTs-Mon",
    "QDS R Off": "QDSROffTs-Mon",
}


class Temperatures:
    """."""

    REGION_TEMPS = [CENTRAL_COIL, LATERAL_COIL_D, LATERAL_COIL_U]

    def __init__(self, device):
        """."""
        self.device = device

        self.apply_device_pref()

        coldbus = {  # noqa: F841
            "channel": self.device.substitute(propty="ColdBusTemp-Mon"),
            "name": "ColdBus",
            "color": "green",
        }

        bottomyoke = {  # noqa: F841
            "channel": self.device.substitute(propty="BottomYokeTemp-Mon"),
            "name": "BottomYoke",
            "color": "green",
        }

        us20k = {  # noqa: F841
            "channel": self.device.substitute(propty="US_20KHeatSinkTemp-Mon"),
            "name": "US_20K",
            "color": "green",
        }

        corner = {  # noqa: F841
            "channel": self.device.substitute(
                propty="Corner_BaseFrameTemp-Mon"
            ),
            "name": "Corner_BaseFrame",
            "color": "green",
        }

        uschambersup = {  # noqa: F841
            "channel": self.device.substitute(propty="US_ChamberSupTemp-Mon"),
            "name": "US_ChamberSup",
            "color": "green",
        }

        heatsink = {  # noqa: F841
            "channel": self.device.substitute(
                propty="HeatSink_BaseFrameTemp-Mon"
            ),
            "name": "HeatSink_BaseFrame",
            "color": "green",
        }

        dschambersup = {  # noqa: F841
            "channel": self.device.substitute(propty="DS_ChamberSupTemp-Mon"),
            "name": "DS_ChamberSup",
            "color": "green",
        }

        ds20kshieldlid = {  # noqa: F841
            "channel": self.device.substitute(
                propty="DS_20KShieldLidTemp-Mon"
            ),
            "name": "DS_20KShieldLid",
            "color": "green",
        }

        ds60kshieldlid = {  # noqa: F841
            "channel": self.device.substitute(
                propty="DS_60KShieldLidTemp-Mon"
            ),
            "name": "DS_60KShieldLid",
            "color": "green",
        }

        ds4081st = {  # noqa: F841
            "channel": self.device.substitute(propty="DS408_1stStageTemp-Mon"),
            "name": "DS408_1stStage",
            "color": "green",
        }

        us4081st = {  # noqa: F841
            "channel": self.device.substitute(propty="US408_1stStageTemp-Mon"),
            "name": "US408_1stStage",
            "color": "green",
        }

        ds4082nd = {  # noqa: F841
            "channel": self.device.substitute(propty="DS408_2ndStageTemp-Mon"),
            "name": "DS408_2ndStage",
            "color": "green",
        }

        us4082nd = {  # noqa: F841
            "channel": self.device.substitute(propty="US408_2ndStageTemp-Mon"),
            "name": "US408_2ndStage",
            "color": "green",
        }

        t20kshieldlid = {  # noqa: F841
            "channel": self.device.substitute(propty="T_20KShieldLidTemp-Mon"),
            "name": "T_20KShieldLid",
            "color": "green",
        }

        t60kshieldlid = {  # noqa: F841
            "channel": self.device.substitute(propty="T_60KShieldLidTemp-Mon"),
            "name": "T_60KShieldLid",
            "color": "green",
        }

        us4151st = {  # noqa: F841
            "channel": self.device.substitute(propty="US415_1stStageTemp-Mon"),
            "name": "US415_1stStage",
            "color": "green",
        }

        ushotend = {  # noqa: F841
            "channel": self.device.substitute(propty="US_CLNHotEndTemp-Mon"),
            "name": "US_CLNHotEnd",
            "color": "green",
        }

        us4152nd = {  # noqa: F841
            "channel": self.device.substitute(propty="US415_2ndStageTemp-Mon"),
            "name": "US415_2ndStage",
            "color": "green",
        }

        uscoldend = {  # noqa: F841
            "channel": self.device.substitute(propty="US_CLNColdEndTemp-Mon"),
            "name": "US_CLNColdEnd",
            "color": "green",
        }

        self.central_dump = [
            json.dumps(CENTRAL_COIL["tc2"]),
            json.dumps(CENTRAL_COIL["bc3"]),
            json.dumps(CENTRAL_COIL["cenchamber"]),
        ]
        self.lateral_d = [
            json.dumps(LATERAL_COIL_D["dstl6"]),
            json.dumps(LATERAL_COIL_D["dsbl1"]),
            json.dumps(LATERAL_COIL_D["ds"]),
        ]
        self.lateral_u = [
            json.dumps(LATERAL_COIL_U["ustl2"]),
            json.dumps(LATERAL_COIL_U["usbl5"]),
            json.dumps(LATERAL_COIL_U["us"]),
        ]

        # json.dumps(coldbus),
        # json.dumps(bottomyoke),
        # json.dumps(us20k),
        # json.dumps(corner),
        # json.dumps(uschambersup),
        # json.dumps(heatsink),
        # json.dumps(dschambersup),
        # json.dumps(ds20kshieldlid),
        # json.dumps(ds60kshieldlid),
        # json.dumps(ds4081st),
        # json.dumps(us4081st),
        # json.dumps(ds4082nd),
        # json.dumps(us4082nd),
        # json.dumps(t20kshieldlid),
        # json.dumps(t60kshieldlid),
        # json.dumps(us4151st),
        # json.dumps(ushotend),
        # json.dumps(us4152nd),
        # json.dumps(uscoldend),

        self.dump = self.central_dump + self.lateral_d + self.lateral_u

    def apply_device_pref(self) -> None:
        """."""
        for temp in self.REGION_TEMPS:
            for _key, value in temp.items():
                try:
                    value["channel"] = self.device.substitute(
                        propty=value["channel"]
                    )
                except Exception: 
                    continue

    def get_curves(self) -> list[str]:
        """."""
        return self.dump


class PowerSupplies:
    """."""

    def __init__(self, device):
        """."""
        self.device = device

        self.ps1 = {
            "channel": device.substitute(
                propty=MAIN_CONTROL_PVS["PS CenCoil"]["Current"]
            ),
            "name": MAIN_CONTROL_PVS["PS CenCoil"]["Name"],
            "color": "red",
            "lineStyle": GraphStyle.Solid,
            "lineWidth": 2,
        }

        self.ps2 = {
            "channel": device.substitute(
                propty=MAIN_CONTROL_PVS["PS LatCoil"]["Current"]
            ),
            "name": MAIN_CONTROL_PVS["PS LatCoil"]["Name"],
            "color": "green",
            "lineStyle": GraphStyle.Solid,
            "lineWidth": 2,
        }

    def get_ps1(self):
        """."""
        return [json.dumps(self.ps1)]

    def get_ps2(self):
        """."""
        return [json.dumps(self.ps2)]

    def get_all(self):
        """."""
        return self.get_ps1() + self.get_ps2()


class Correctors:
    """."""

    def __init__(self, device):
        """."""
        self.device = device

        ps1 = {
            "channel": device.substitute(
                propty=MAIN_CONTROL_PVS["PS CenCoil"]["Current"]
            ),
            "name": MAIN_CONTROL_PVS["PS CenCoil"]["Name"],
            "color": "red",
            "lineStyle": GraphStyle.Solid,
        }

        ps2 = {
            "channel": device.substitute(
                propty=MAIN_CONTROL_PVS["PS LatCoil"]["Current"]
            ),
            "name": MAIN_CONTROL_PVS["PS LatCoil"]["Name"],
            "color": "green",
            "lineStyle": GraphStyle.Solid,
        }

        self.dump = [json.dumps(ps1), json.dumps(ps2)]

    def get_all(self):
        """."""
        return self.dump
