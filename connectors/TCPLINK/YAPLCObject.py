#!/usr/bin/env python
# -*- coding: utf-8 -*-
# YAPLC connector, based on LPCObject.py and LPCAppObjet.py
# from PLCManager
from threading import Lock

from loguru import logger
from wxasync import StartCoroutine

from Beremiz.connectors.TCPLINK.YAPLCProto import YAPLCProto
from Beremiz.connectors.UDPLINK.YAPLCObject import YAPLCObject_UDP


class YAPLCObject_TCP(YAPLCObject_UDP):
    def __init__(self, confnodesroot, comportstr):

        """
        Args:
            confnodesroot:
            comportstr:
        """
        self.TransactionLock = Lock()
        self.PLCStatus = "Disconnected"
        self.confnodesroot = confnodesroot
        self.PLCprint = confnodesroot.logger.write
        self._Idxs = []
        self.ip = comportstr
        self.TransactionLock.acquire()
        try:
            self.Connection = YAPLCProto(comportstr, 8080, 5)
        except Exception as e:
            logger.debug(str(e) + "\n")
            self.Connection = None
            self.PLCStatus = None  # ProjectController is responsible to set "Disconnected" status
            StartCoroutine(self.confnodesroot.CloseConnector(), self.confnodesroot.AppFrame)
        self.TransactionLock.release()
        self.errCount = 0
        self.lasttime = 0

    def close(self):
        if self.Connection:
            self.Connection.close()
