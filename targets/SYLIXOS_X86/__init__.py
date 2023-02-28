#!/usr/bin/env python
# -*- coding: utf-8 -*-
from Beremiz.targets.toolchain_platformio import toolchain_platformio


class SYLIXOS_X86_target(toolchain_platformio):
    dlopen_prefix = ""
    extension = "so"
    platform = 'sylixos_x86'
    framework = ''
    board = ''
    build_flags = []
    exe = 'program.dll'
    static = False
    libs = ['plc_app']

    def getBoard(self, model=None):
        pass

    def getPlatform(self):
        return self.platform
