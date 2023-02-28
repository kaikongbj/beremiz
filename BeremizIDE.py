#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This file is part of Beremiz, a Integrated Development Environment for
# programming IEC 61131-3 automates supporting plcopen standard and CanFestival.
#
# Copyright (C) 2007: Edouard TISSERANT and Laurent BESSARD
# Copyright (C) 2016: Andrey Skvortsov <andrej.skvortzov@gmail.com>
#
# See COPYING file for copyrights details.
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.


import asyncio
import locale
import os
import pickle
import random
import shutil
import signal
import sys
import tempfile
import time
import traceback
from threading import Lock, Timer, currentThread
from time import time as gettime

import wx.lib.buttons
import wx.lib.statbmp
import wx.stc
from loguru import logger
from wxasync import StartCoroutine

from APPVersion import appchannel
from Beremiz import version
from Beremiz.IDEFrame import \
    TITLE, \
    EDITORTOOLBAR, \
    FILEMENU, \
    EDITMENU, \
    DISPLAYMENU, \
    PROJECTTREE, \
    POUINSTANCEVARIABLESPANEL, \
    LIBRARYTREE, \
    PAGETITLES, \
    IDEFrame, \
    EncodeFileSystemPath, \
    DecodeFileSystemPath, ID_PLCOPENEDITOREDITORTOOLBARCOIL, ID_PLCOPENEDITOREDITORTOOLBARCONTACT, USETAB, \
    ID_PLCOPENEDITOREDITORTOOLBARCOMMENT, ID_PLCOPENEDITOREDITORTOOLBARVARIABLE, ID_PLCOPENEDITOREDITORTOOLBARBLOCK, \
    ID_PLCOPENEDITOREDITORTOOLBARPOWERRAIL, ID_PLCOPENEDITOREDITORTOOLBARINITIALSTEP, ID_PLCOPENEDITOREDITORTOOLBARSTEP, \
    ID_PLCOPENEDITOREDITORTOOLBARCONNECTION, ID_PLCOPENEDITOREDITORTOOLBARACTIONBLOCK, \
    ID_PLCOPENEDITOREDITORTOOLBARTRANSITION, ID_PLCOPENEDITOREDITORTOOLBARDIVERGENCE, \
    ID_PLCOPENEDITOREDITORTOOLBARMOTION, ID_PLCOPENEDITOREDITORTOOLBARRUNG, ID_PLCOPENEDITOREDITORTOOLBARBRANCH, \
    ID_PLCOPENEDITOREDITORTOOLBARJUMP
from Beremiz.LocalRuntimeMixin import LocalRuntimeMixin
from Beremiz.connectors import ConnectorFactory
from Beremiz.controls import EnhancedStatusBar
from Beremiz.editors.LDViewer import LD_Viewer
from Beremiz.editors.SFCViewer import SFC_Viewer
from Beremiz.graphics.GraphicCommons import MODE_JUMP, FREEDRAWING_MODE, MODE_COIL, MODE_CONTACT, MODE_COMMENT, \
    MODE_VARIABLE, MODE_BLOCK, MODE_POWERRAIL, MODE_INITIALSTEP, MODE_STEP, MODE_CONNECTION, MODE_ACTION, \
    MODE_TRANSITION, MODE_DIVERGENCE, DRIVENDRAWING_MODE
from Beremiz.plcopen.structures import ST_KEYWORDS, IL_KEYWORDS
from Beremiz.util.ProcessLogger import ProcessLogger
from Beremiz.util.paths import Bpath
from backend.local_port import localPort
from backend.mdns import mdns
from bvpac.oem import oem
from globalobj import home_path, globalOBJ
from webviewcef import Webview
from .ProjectController import ProjectController, GetAddMenuItems, MATIEC_ERROR_MODEL
from .controls.CustomStyledTextCtrl import CustomStyledTextCtrl
from .controls.LogViewer import LogViewer
from .dialogs.AboutDialog import ShowAboutDialog
from .editors.DataTypeEditor import DataTypeEditor
from .editors.EditorPanel import EditorPanel
from .editors.ResourceEditor import ConfigurationEditor, ResourceEditor
from .editors.TextViewer import TextViewer
from .editors.Viewer import Viewer
from .plcopen.types_enums import \
    ComputeConfigurationName, \
    LOCATION_CONFNODE, \
    LOCATION_MODULE, \
    LOCATION_GROUP, \
    LOCATION_VAR_INPUT, \
    LOCATION_VAR_OUTPUT, \
    LOCATION_VAR_MEMORY, \
    ITEM_PROJECT, \
    ITEM_RESOURCE, \
    ITEM_CONFNODE, ITEMS_VARIABLE, ITEM_ACTION, ITEM_TRANSITION, ITEM_PROGRAM, ITEM_FUNCTIONBLOCK, ITEM_CONFIGURATION, \
    ITEM_POU, ITEM_DATATYPE
from .util.BitmapLibrary import GetBitmap
from .util.MiniTextControler import MiniTextControler

_ = wx.GetTranslation


def AppendMenu(parent, help, id, kind, text):
    return parent.Append(wx.MenuItem(helpString=help, id=id, kind=kind, text=text))


MAX_RECENT_PROJECTS = 9

if wx.Platform == '__WXMSW__':
    faces = {
        'mono': 'Courier New',
        'size': 8,
    }
else:
    faces = {
        'mono': 'FreeMono',
        'size': 10,
    }

MainThread = currentThread().ident
REFRESH_PERIOD = 0.1


class LogPseudoFile(object):
    """ Base class for file like objects to facilitate StdOut for the Shell."""

    def __init__(self, output, risecall, logf):
        self.red_white = 1
        self.red_yellow = 2
        self.black_white = wx.stc.STC_STYLE_DEFAULT
        self.output = output
        self.risecall = risecall
        # to prevent rapid fire on rising log panel
        self.rising_timer = 0
        self.StackLock = Lock()
        self.YieldLock = Lock()
        self.RefreshLock = Lock()
        self.TimerAccessLock = Lock()
        self.stack = []
        self.LastRefreshTime = gettime()
        self.LastRefreshTimer = None
        self.refreshPending = False
        self.logf = logf

    def write(self, s, style=None):
        if not isinstance(s, str): s = s.decode()
        if not s.endswith('\n'): s += '\n'
        if self.logf is not None:
            self.logf.write(s)
            self.logf.flush()
        self.StackLock.acquire()
        self.stack.append((s, style))
        self.StackLock.release()
        current_time = gettime()
        with self.TimerAccessLock:
            if self.LastRefreshTimer is not None:
                self.LastRefreshTimer.cancel()
                self.LastRefreshTimer = None
        elapsed = current_time - self.LastRefreshTime
        if elapsed > REFRESH_PERIOD:
            self._should_write()
        else:
            with self.TimerAccessLock:
                if self.LastRefreshTimer is None:
                    self.LastRefreshTimer = Timer(REFRESH_PERIOD - elapsed, self._timer_expired)
                    self.LastRefreshTimer.start()

    def _timer_expired(self):
        self._should_write()
        with self.TimerAccessLock:
            self.LastRefreshTimer = None

    def _should_write(self):
        if MainThread == currentThread().ident:
            app = wx.GetApp()
            if app is not None:
                self._write()
                if self.YieldLock.acquire(False):
                    app.Yield()
                    self.YieldLock.release()
        else:
            with self.RefreshLock:
                if not self.refreshPending:
                    self.refreshPending = True
                    wx.CallAfter(self._write)

    def _write(self):
        if self.output:
            with self.RefreshLock:
                self.output.Freeze()
                self.output.AnnotationClearAll()
                self.StackLock.acquire()
                for s, style in self.stack:
                    if style is None:
                        style = self.black_white
                    if style != self.black_white:
                        self.output.StartStyling(self.output.GetLength())

                    # Temporary deactivate read only mode on StyledTextCtrl for
                    # adding text. It seems that text modifications, even
                    # programmatically, are disabled in StyledTextCtrl when read
                    # only is active
                    start_pos = self.output.GetLength()
                    self.output.SetReadOnly(False)
                    self.output.AppendText(s)
                    self.output.SetReadOnly(True)
                    text_len = self.output.GetLength() - start_pos

                    if style != self.black_white:
                        self.output.SetStyling(text_len, style)
                self.stack = []
                self.StackLock.release()
                self.output.ScrollToEnd()
                self.output.Thaw()
                self.LastRefreshTime = gettime()
                newtime = time.time()
                if newtime - self.rising_timer > 1:
                    self.risecall(self.output)
                self.rising_timer = newtime
                self.refreshPending = False

    def write_warning(self, s):
        self.write(s, self.red_white)

    def write_error(self, s):
        self.write(s, self.red_yellow)

    def error(self, s):
        self.write(s, self.red_yellow)

    def warning(self, s):
        self.write(s, self.red_white)

    def info(self, s):
        self.write(s, self.black_white)

    def flush(self):
        # Temporary deactivate read only mode on StyledTextCtrl for clearing
        # text. It seems that text modifications, even programmatically, are
        # disabled in StyledTextCtrl when read only is active
        self.output.SetReadOnly(False)
        self.output.SetText("")
        self.output.SetReadOnly(True)

    def isatty(self):
        return False

    def progress(self, text):
        l = max(self.output.GetLineCount() - 2, 0)
        self.output.AnnotationSetText(l, text)
        self.output.AnnotationSetVisible(wx.stc.STC_ANNOTATION_BOXED)
        self.output.AnnotationSetStyle(l, self.black_white)
        if self.YieldLock.acquire(False):
            app = wx.GetApp()
            app.Yield()
            self.YieldLock.release()


ID_FILEMENURECENTPROJECTS = wx.NewId()


class Beremiz(IDEFrame, LocalRuntimeMixin):
    running = True

    def _init_utils(self):
        self.ConfNodeMenu = wx.Menu(title='')
        self.RecentProjectsMenu = wx.Menu(title='')
        self.TutorialsProjectsMenu = wx.Menu(title='')

        IDEFrame._init_utils(self)

    def _init_coll_FileMenu_Items(self, parent):
        AppendMenu(parent, help='', id=wx.ID_NEW,
                   kind=wx.ITEM_NORMAL, text=_(u'New') + '\tCTRL+N')
        AppendMenu(parent, help='', id=wx.ID_OPEN,
                   kind=wx.ITEM_NORMAL, text=_(u'Open') + '\tCTRL+O')
        parent.Append(ID_FILEMENURECENTPROJECTS, _("&Recent Projects"), self.RecentProjectsMenu)
        parent.AppendSeparator()
        parent.Append(wx.ID_ANY, _("&Tutorials and Examples"), self.TutorialsProjectsMenu)

        exemples_dir = os.path.join(home_path, "demo")
        project_list = sorted(os.listdir(exemples_dir))

        for idx, dirname in enumerate(project_list):
            text = u'&%d: %s' % (idx + 1, dirname)

            item = self.TutorialsProjectsMenu.Append(wx.ID_ANY, text, '')

            projectpath = os.path.join(exemples_dir, dirname)

            def OpenExemple(event, projectpath=projectpath):
                if self.CTR is not None and not self.CheckSaveBeforeClosing():
                    return

                self.OpenProject(projectpath)
                if not self.CTR.CheckProjectPathPerm():
                    self.ResetView()

            self.Bind(wx.EVT_MENU, OpenExemple, item)
        parent.AppendSeparator()
        AppendMenu(parent, help='', id=wx.ID_SAVE,
                   kind=wx.ITEM_NORMAL, text=_(u'Save') + '\tCTRL+S')
        AppendMenu(parent, help='', id=wx.ID_SAVEAS,
                   kind=wx.ITEM_NORMAL, text=_(u'Save as') + '\tCTRL+SHIFT+S')
        AppendMenu(parent, help='', id=wx.ID_CLOSE,
                   kind=wx.ITEM_NORMAL, text=_(u'Close Tab') + '\tCTRL+W')
        AppendMenu(parent, help='', id=wx.ID_CLOSE_ALL,
                   kind=wx.ITEM_NORMAL, text=_(u'Close Project') + '\tCTRL+SHIFT+W')
        parent.AppendSeparator()
        AppendMenu(parent, help='', id=wx.ID_FILE9,
                   kind=wx.ITEM_NORMAL, text=_(u'Package Project'))
        parent.AppendSeparator()
        AppendMenu(parent, help='', id=wx.ID_PAGE_SETUP,
                   kind=wx.ITEM_NORMAL, text=_(u'Page Setup') + '\tCTRL+ALT+P')
        AppendMenu(parent, help='', id=wx.ID_PREVIEW,
                   kind=wx.ITEM_NORMAL, text=_(u'Preview') + '\tCTRL+SHIFT+P')
        AppendMenu(parent, help='', id=wx.ID_PRINT,
                   kind=wx.ITEM_NORMAL, text=_(u'Print') + '\tCTRL+P')
        parent.AppendSeparator()
        AppendMenu(parent, help='', id=wx.ID_EXIT,
                   kind=wx.ITEM_NORMAL, text=_(u'Quit') + '\tCTRL+Q')

        self.Bind(wx.EVT_MENU, self.OnNewProjectMenu, id=wx.ID_NEW)
        self.Bind(wx.EVT_MENU, self.OnOpenProjectMenu, id=wx.ID_OPEN)
        self.Bind(wx.EVT_MENU, self.OnSaveProjectMenu, id=wx.ID_SAVE)
        self.Bind(wx.EVT_MENU, self.OnPackageProjectMenu, id=wx.ID_FILE9)
        self.Bind(wx.EVT_MENU, self.OnSaveProjectAsMenu, id=wx.ID_SAVEAS)
        self.Bind(wx.EVT_MENU, self.OnCloseTabMenu, id=wx.ID_CLOSE)
        self.Bind(wx.EVT_MENU, self.OnCloseProjectMenu, id=wx.ID_CLOSE_ALL)
        self.Bind(wx.EVT_MENU, self.OnPageSetupMenu, id=wx.ID_PAGE_SETUP)
        self.Bind(wx.EVT_MENU, self.OnPreviewMenu, id=wx.ID_PREVIEW)
        self.Bind(wx.EVT_MENU, self.OnPrintMenu, id=wx.ID_PRINT)
        self.Bind(wx.EVT_MENU, self.OnQuitMenu, id=wx.ID_EXIT)

        self.AddToMenuToolBar([(wx.ID_NEW, "new", _(u'New'), None),
                               (wx.ID_OPEN, "open", _(u'Open'), None),
                               (wx.ID_SAVE, "save", _(u'Save'), None),
                               (wx.ID_SAVEAS, "saveas", _(u'Save As...'), None),
                               (wx.ID_PRINT, "print", _(u'Print'), None)])

    def _RecursiveAddMenuItems(self, menu, items):
        for name, text, helpstr, children in items:
            if len(children) > 0:
                new_menu = wx.Menu(title='')
                menu.AppendSubMenu(new_menu, text)
                self._RecursiveAddMenuItems(new_menu, children)
            else:
                item = menu.Append(wx.MenuItem(text=text, helpString=helpstr, kind=wx.ITEM_NORMAL, id=wx.ID_ANY))
                self.Bind(wx.EVT_MENU, self.GetAddConfNodeFunction(name), item)

    def _init_coll_AddMenu_Items(self, parent):
        IDEFrame._init_coll_AddMenu_Items(self, parent, False)
        self._RecursiveAddMenuItems(parent, GetAddMenuItems())

    def _init_coll_HelpMenu_Items(self, parent):
        def handler(event):
            return wx.MessageBox(
                version.GetCommunityHelpMsg(),
                _(u'Community support'),
                wx.OK | wx.ICON_INFORMATION)

        item = parent.Append(wx.ID_ANY, _(u'Community support'), '')
        self.Bind(wx.EVT_MENU, handler, item)

        parent.Append(wx.MenuItem(helpString='', id=wx.ID_ABOUT,
                                  kind=wx.ITEM_NORMAL, text=_(u'About')))
        self.Bind(wx.EVT_MENU, self.OnAboutMenu, id=wx.ID_ABOUT)

    def _init_coll_ConnectionStatusBar_Fields(self, parent):
        parent.SetFieldsCount(5)

        parent.SetStatusText(i=0, text='')
        parent.SetStatusText(i=1, text='')
        parent.SetStatusText(i=2, text='')
        parent.SetStatusText(i=3, text='')
        parent.SetStatusText(i=4, text='')

        parent.SetStatusWidths([80, 300, -1, 300, 200])

    def _init_ctrls(self, prnt):
        IDEFrame._init_ctrls(self, prnt)

        self.EditMenuSize = self.EditMenu.GetMenuItemCount()

        inspectorID = wx.NewId()
        self.Bind(wx.EVT_MENU, self.OnOpenWidgetInspector, id=inspectorID)
        accels = [wx.AcceleratorEntry(wx.ACCEL_CTRL | wx.ACCEL_ALT, ord('I'), inspectorID)]

        self.methodLock = Lock()

        for method, shortcut in [("Stop", wx.WXK_F4),
                                 ("Run", wx.WXK_F5),
                                 ("Transfer", wx.WXK_F6),
                                 ("Connect", wx.WXK_F7),
                                 ("Clean", wx.WXK_F9),
                                 ("Build", wx.WXK_F11)]:
            def OnMethodGen(obj, meth):
                def OnMethod(evt):
                    if obj.CTR is not None:
                        if obj.methodLock.acquire(False):
                            obj.CTR.CallMethod('_' + meth)
                            obj.methodLock.release()
                            wx.CallAfter(obj.RefreshStatusToolBar)
                        else:
                            # Postpone call if one of method already running
                            # can happen because of long method using log,
                            # itself calling wx.Yield
                            wx.CallLater(50, OnMethod, evt)

                return OnMethod

            newid = wx.NewId()
            self.Bind(wx.EVT_MENU, OnMethodGen(self, method), id=newid)
            accels += [wx.AcceleratorEntry(wx.ACCEL_NORMAL, shortcut, newid)]

        self.SetAcceleratorTable(wx.AcceleratorTable(accels))

        self.LogConsole = CustomStyledTextCtrl(
            name='LogConsole', parent=self.BottomNoteBook, pos=wx.Point(0, 0),
            size=wx.Size(0, 0))
        self.LogConsole.Bind(wx.EVT_SET_FOCUS, self.OnLogConsoleFocusChanged)
        self.LogConsole.Bind(wx.EVT_KILL_FOCUS, self.OnLogConsoleFocusChanged)
        self.LogConsole.Bind(wx.stc.EVT_STC_UPDATEUI, self.OnLogConsoleUpdateUI)
        self.LogConsole.SetReadOnly(True)
        self.LogConsole.SetWrapMode(wx.stc.STC_WRAP_CHAR)
        if wx.Platform == '__WXMSW__':
            self.faces = {
                'mono': 'Courier New',
                'size': 8,
            }
        else:
            self.faces = {
                'mono': 'Courier',
                'size': 10,
            }
        # Define Log Console styles
        self.LogConsole.StyleSetSpec(wx.stc.STC_STYLE_DEFAULT, "face:%(mono)s,size:%(size)d" % self.faces)
        self.LogConsole.StyleClearAll()
        self.LogConsole.StyleSetSpec(1, "face:%(mono)s,fore:#FF0000,size:%(size)d" % self.faces)
        self.LogConsole.StyleSetSpec(2, "face:%(mono)s,fore:#FF0000,back:#FFFF00,size:%(size)d" % self.faces)

        # Define Log Console markers
        self.LogConsole.SetMarginSensitive(1, True)
        self.LogConsole.SetMarginType(1, wx.stc.STC_MARGIN_SYMBOL)
        self.LogConsole.MarkerDefine(0, wx.stc.STC_MARK_CIRCLE, "BLACK", "RED")

        self.LogConsole.SetModEventMask(wx.stc.STC_MOD_INSERTTEXT)
        self.LogConsole.SetCaretPeriod(0)

        self.LogConsole.Bind(wx.stc.EVT_STC_MARGINCLICK, self.OnLogConsoleMarginClick)
        self.LogConsole.Bind(wx.stc.EVT_STC_MODIFIED, self.OnLogConsoleModified)

        self.MainTabs["LogConsole"] = (self.LogConsole, _("Console"))
        self.BottomNoteBook.AddPage(*self.MainTabs["LogConsole"])
        # self.BottomNoteBook.Split(self.BottomNoteBook.GetPageIndex(self.LogConsole), wx.RIGHT)

        self.LogViewer = LogViewer(self.BottomNoteBook, self)
        self.MainTabs["LogViewer"] = (self.LogViewer, _("PLC Log"))
        self.BottomNoteBook.AddPage(*self.MainTabs["LogViewer"])
        # self.BottomNoteBook.Split(self.BottomNoteBook.GetPageIndex(self.LogViewer), wx.RIGHT)

        StatusToolBar = wx.ToolBar(self, -1, wx.DefaultPosition, wx.DefaultSize,
                                   wx.TB_FLAT | wx.TB_HORIZONTAL | wx.NO_BORDER)
        StatusToolBar.SetToolBitmapSize(wx.Size(25, 25))
        StatusToolBar.Realize()
        self.Panes["StatusToolBar"] = StatusToolBar
        self.AUIManager.AddPane(StatusToolBar, wx.aui.AuiPaneInfo().
                                Name("StatusToolBar").Caption(_("Status ToolBar")).
                                ToolbarPane().Top().Position(1).
                                LeftDockable(False).RightDockable(False))

        self.AUIManager.Update()

        self.ConnectionStatusBar = EnhancedStatusBar.EnhancedStatusBar(self, style=wx.STB_SIZEGRIP)
        self._init_coll_ConnectionStatusBar_Fields(self.ConnectionStatusBar)
        self.btnUpdate = wx.Button(self.ConnectionStatusBar, label=_('update'))
        self.ProgressStatusBar = wx.Gauge(self.ConnectionStatusBar, -1, range=100)
        # self.ConnectionStatusBar.AddWidget(self.updateBar, esb.ESB_EXACT_FIT, esb.ESB_EXACT_FIT, pos=1)
        self.ConnectionStatusBar.AddWidget(self.btnUpdate, EnhancedStatusBar.ESB_ALIGN_LEFT,
                                           EnhancedStatusBar.ESB_ALIGN_CENTER_VERTICAL, pos=0)
        self.ConnectionStatusBar.AddWidget(self.ProgressStatusBar, EnhancedStatusBar.ESB_EXACT_FIT,
                                           EnhancedStatusBar.ESB_EXACT_FIT, 2)
        self.ProgressStatusBar.Hide()
        self.btnUpdate.Hide()
        self.SetStatusBar(self.ConnectionStatusBar)
        win = wx.MDIChildFrame(self, -1, _("HomePage"))
        self.homePage = Webview(win, "HomePage")
        self.homePage.load_url('http://localhost:%d/' % localPort.port)
        win.Maximize()
        win.Show(True)

    def __init_execute_path(self):
        if os.name == 'nt':
            # on windows, desktop shortcut launches Beremiz.py
            # with working dir set to mingw/bin.
            # then we prefix CWD to PATH in order to ensure that
            # commands invoked by build process by default are
            # found here.
            os.environ["PATH"] = os.getcwd() + ';' + os.environ["PATH"]

    def __init__(self, parent, projectOpen=None, buildpath=None, ctr=None, debug=True, logf=None):

        # Add beremiz's icon in top left corner of the frame
        self.title = oem.title
        self.parent = parent
        self.icon = wx.Icon(Bpath("images", "brz.ico"), wx.BITMAP_TYPE_ICO)
        self.__init_execute_path()

        IDEFrame.__init__(self, parent, debug)
        self.Log = LogPseudoFile(self.LogConsole, self.SelectTab, logf)

        LocalRuntimeMixin.__init__(self, self.Log)
        self.local_runtime = None
        self.runtime_port = None
        self.local_runtime_tmpdir = None

        self.LastPanelSelected = None

        # Define Tree item icon list
        self.LocationImageList = wx.ImageList(16, 16)
        self.LocationImageDict = {}

        # Icons for location items
        for imgname, itemtype in [
            ("CONFIGURATION", LOCATION_CONFNODE),
            ("RESOURCE", LOCATION_MODULE),
            ("PROGRAM", LOCATION_GROUP),
            ("VAR_INPUT", LOCATION_VAR_INPUT),
            ("VAR_OUTPUT", LOCATION_VAR_OUTPUT),
            ("VAR_LOCAL", LOCATION_VAR_MEMORY)]:
            self.LocationImageDict[itemtype] = self.LocationImageList.Add(GetBitmap(imgname))

        # Icons for other items
        for imgname, itemtype in [
            ("Extension", ITEM_CONFNODE)]:
            self.TreeImageDict[itemtype] = self.TreeImageList.Add(GetBitmap(imgname))

        if projectOpen is not None:
            projectOpen = DecodeFileSystemPath(projectOpen, False)

        if projectOpen is not None and os.path.isdir(projectOpen):
            self.CTR = ProjectController(self, self.Log)
            self.CTR.SetAppFrame(self, self.Log)
            self.Controler = self.CTR
            result, _err = self.CTR.LoadProject(projectOpen, buildpath)
            if not result:
                self.LibraryPanel.SetController(self.Controler)
                self.ProjectTree.Enable(True)
                self.PouInstanceVariablesPanel.SetController(self.Controler)
                self.RefreshConfigRecentProjects(os.path.abspath(projectOpen))
                self.RefreshAfterLoad()
            else:
                self.ResetView()
                self.ShowErrorMessage(result)
        else:
            self.CTR = ctr
            self.Controler = ctr
            if ctr is not None:
                ctr.SetAppFrame(self, self.Log)
                self.LibraryPanel.SetController(self.Controler)
                self.ProjectTree.Enable(True)
                self.PouInstanceVariablesPanel.SetController(self.Controler)
                self.RefreshAfterLoad()
        if self.EnableDebug:
            self.DebugVariablePanel.SetDataProducer(self.CTR)

        self.Bind(wx.EVT_CLOSE, self.OnCloseFrame)
        self._Refresh(TITLE, EDITORTOOLBAR, FILEMENU, EDITMENU, DISPLAYMENU)
        self.RefreshAll()
        self.LogConsole.SetFocus()

        signal.signal(signal.SIGTERM, self.signalTERM_handler)

    def RefreshTitle(self):
        name = self.title
        if self.CTR is not None:
            projectname = self.CTR.GetProjectName()
            if self.CTR.ProjectTestModified():
                projectname = "~%s~" % projectname
            self.SetTitle("%s - %s" % (name, projectname))
        else:
            self.SetTitle(name)

    def StartLocalRuntime(self, taskbaricon=True):
        if (self.local_runtime is None) or (self.local_runtime.exitcode is not None):
            self.local_runtime_tmpdir = tempfile.mkdtemp()
            self.runtime_port = int(random.random() * 1000) + 61131
            if hasattr(sys, "frozen"):
                cmdd = "%s \"%s\" -p %s -i localhost %s %s" % (
                    os.path.join(os.path.dirname(sys.executable), "Python36", "python.exe"),
                    Bpath("Beremiz_service.py"),
                    self.runtime_port,
                    {False: "-x 0", True: "-x 1"}[taskbaricon],
                    self.local_runtime_tmpdir)
            else:
                cmdd = "\"%s\" \"%s\" -p %s -i localhost %s %s" % (
                    sys.executable,
                    Bpath("Beremiz_service.py"),
                    self.runtime_port,
                    {False: "-x 0", True: "-x 1"}[taskbaricon],
                    self.local_runtime_tmpdir)
            output_encoding = locale.getdefaultlocale()[1]
            self.local_runtime = ProcessLogger(
                self.Log,
                cmdd,
                no_gui=True,
                timeout=500, keyword=self.local_runtime_tmpdir,
                cwd=self.local_runtime_tmpdir, output_encoding='utf-8')
            self.local_runtime.spin()
            self.Log.write(_('Beremiz_service Started.'))
        return self.runtime_port

    def KillLocalRuntime(self):
        if self.local_runtime is not None:
            # shutdown local runtime
            self.local_runtime.kill(gently=False)
            # clear temp dir
            shutil.rmtree(self.local_runtime_tmpdir)
            self.local_runtime = None

    def OnOpenWidgetInspector(self, evt):
        # Activate the widget inspection tool
        from wx.lib.inspection import InspectionTool
        if not InspectionTool().initialized:
            InspectionTool().Init()

        # Find a widget to be selected in the tree.  Use either the
        # one under the cursor, if any, or this frame.
        wnd = wx.FindWindowAtPointer()
        if not wnd:
            wnd = self
        InspectionTool().Show(wnd, True)

    def OnLogConsoleFocusChanged(self, event):
        try:
            if self.running:
                self.RefreshEditMenu()
        except Exception as ex:
            logger.debug(traceback.format_exc())
        event.Skip()

    def OnLogConsoleUpdateUI(self, event):
        if event.GetUpdated() == wx.stc.STC_UPDATE_SELECTION:
            self.SetCopyBuffer(self.LogConsole.GetSelectedText(), True)
        event.Skip()

    def OnLogConsoleMarginClick(self, event):
        line_idx = self.LogConsole.LineFromPosition(event.GetPosition())
        wx.CallAfter(self.SearchLineForError, self.LogConsole.GetLine(line_idx))
        event.Skip()

    def OnLogConsoleModified(self, event):
        line_idx = self.LogConsole.LineFromPosition(event.GetPosition())
        line = self.LogConsole.GetLine(line_idx)
        if line:
            result = MATIEC_ERROR_MODEL.match(line)
            if result is not None:
                self.LogConsole.MarkerAdd(line_idx, 0)
        event.Skip()

    def SearchLineForError(self, line):
        if self.CTR is not None:
            result = MATIEC_ERROR_MODEL.match(line)
            if result is not None:
                first_line, first_column, last_line, last_column, _error = result.groups()
                self.CTR.ShowError(self.Log,
                                   (int(first_line), int(first_column)),
                                   (int(last_line), int(last_column)))

    def CheckSaveBeforeClosing(self, title=_("Close Project")):
        """Function displaying an Error dialog in PLCOpenEditor.

        :returns: False if closing cancelled.
        """
        if self.CTR.ProjectTestModified():
            dialog = wx.MessageDialog(self,
                                      _("There are changes, do you want to save?"),
                                      title,
                                      wx.YES_NO | wx.CANCEL | wx.ICON_QUESTION)
            answer = dialog.ShowModal()
            # dialog.Destroy()
            if answer == wx.ID_YES:
                if USETAB:
                    for idx in range(self.TabsOpened.GetPageCount()):
                        window = self.TabsOpened.GetPage(idx)
                        if not window.CheckSaveBeforeClosing():
                            return False
                else:
                    for idx in self.ChildWindow():
                        window = idx
                        if window and isinstance(window.Children[0], (
                                Viewer, TextViewer, ResourceEditor, ConfigurationEditor, DataTypeEditor)) and not \
                                window.Children[
                                    0].CheckSaveBeforeClosing():
                            return False
                asyncio.get_event_loop().run_until_complete(self.CTR.SaveProject())
            elif answer == wx.ID_CANCEL:
                return False

        return True

    def GetTabInfos(self, tab):
        if isinstance(tab, EditorPanel) and \
                not isinstance(tab, (Viewer,
                                     TextViewer,
                                     ResourceEditor,
                                     ConfigurationEditor,
                                     DataTypeEditor)):
            return "confnode", tab.Controler.CTNFullName(), tab.GetTagName()
        elif (isinstance(tab, TextViewer) and
              (tab.Controler is None or isinstance(tab.Controler, MiniTextControler))):
            return "confnode", None, tab.GetInstancePath()
        else:
            return IDEFrame.GetTabInfos(self, tab)

    def LoadTab(self, notebook, page_infos):
        if page_infos[0] == "confnode":
            if page_infos[1] is None:
                confnode = self.CTR
            else:
                confnode = self.CTR.GetChildByName(page_infos[1])
            return notebook.GetPageIndex(confnode._OpenView(*page_infos[2:]))
        else:
            return IDEFrame.LoadTab(self, notebook, page_infos)

    # Strange hack required by WAMP connector, using twisted.
    # Twisted reactor needs to be stopped only before quit,
    # since it cannot be restarted
    ToDoBeforeQuit = []

    def AddToDoBeforeQuit(self, Thing):
        self.ToDoBeforeQuit.append(Thing)

    async def TryCloseFrame(self):
        if self.CTR is None or self.CheckSaveBeforeClosing(_("Close Application")):
            self.running = False
            globalOBJ.Exit = True
            # self.updateCmd.close()
            # self.queueData.close()
            # self.updater.terminate()
            # self.updater.join()
            # StartCoroutine(self.app.shutdown,self)
            # sleep(1)
            # StartCoroutine(self.app.cleanup,self)
            if self.CTR is not None:
                self.CTR.KillDebugThread()
                self.CTR._Disconnect()
            self.KillLocalRuntime()

            self.SaveLastState()

            for Thing in self.ToDoBeforeQuit:
                Thing()
            self.ToDoBeforeQuit = []

            return True
        return False

    def OnCloseFrame(self, event):
        loop = asyncio.get_event_loop()
        if loop.run_until_complete(self.TryCloseFrame()):
            self.LogConsole.Disconnect(-1, -1, wx.wxEVT_KILL_FOCUS)
            mdns.close()
            event.Skip()
        else:
            # prevent event to continue, i.e. cancel closing
            event.Veto()

    def signalTERM_handler(self, sig, frame):
        print("Signal TERM caught: kill local runtime and quit, no save")
        self.KillLocalRuntime()
        sys.exit()

    def RefreshFileMenu(self):
        self.RefreshRecentProjectsMenu()

        MenuToolBar = self.Panes["MenuToolBar"]
        if self.CTR is not None:
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected >= 0:
                    window = self.TabsOpened.GetPage(selected)
                    viewer_is_modified = window.IsModified()
                    is_viewer = isinstance(window, Viewer)
                else:
                    viewer_is_modified = is_viewer = False
                if self.TabsOpened.GetPageCount() > 0:
                    self.FileMenu.Enable(wx.ID_CLOSE, True)
                    if is_viewer:
                        self.FileMenu.Enable(wx.ID_PREVIEW, True)
                        self.FileMenu.Enable(wx.ID_PRINT, True)
                        MenuToolBar.EnableTool(wx.ID_PRINT, True)
                    else:
                        self.FileMenu.Enable(wx.ID_PREVIEW, False)
                        self.FileMenu.Enable(wx.ID_PRINT, False)
                        MenuToolBar.EnableTool(wx.ID_PRINT, False)
                else:
                    self.FileMenu.Enable(wx.ID_CLOSE, False)
                    self.FileMenu.Enable(wx.ID_PREVIEW, False)
                    self.FileMenu.Enable(wx.ID_PRINT, False)
                    MenuToolBar.EnableTool(wx.ID_PRINT, False)
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    window = selected.Children[0]
                    is_viewer = isinstance(window, Viewer)
                    if is_viewer:
                        viewer_is_modified = window.IsModified()
                    else:
                        viewer_is_modified = is_viewer = False
                else:
                    viewer_is_modified = is_viewer = False
                if len(self.ChildWindow()) > 0:
                    self.FileMenu.Enable(wx.ID_CLOSE, True)
                    self.FileMenu.Enable(wx.ID_FILE9, True)
                    if is_viewer:
                        self.FileMenu.Enable(wx.ID_PREVIEW, True)
                        self.FileMenu.Enable(wx.ID_PRINT, True)
                        MenuToolBar.EnableTool(wx.ID_PRINT, True)
                    else:
                        self.FileMenu.Enable(wx.ID_PREVIEW, False)
                        self.FileMenu.Enable(wx.ID_PRINT, False)
                        MenuToolBar.EnableTool(wx.ID_PRINT, False)
                else:
                    self.FileMenu.Enable(wx.ID_CLOSE, False)
                    self.FileMenu.Enable(wx.ID_FILE9, False)
                    self.FileMenu.Enable(wx.ID_PREVIEW, False)
                    self.FileMenu.Enable(wx.ID_PRINT, False)
                    MenuToolBar.EnableTool(wx.ID_PRINT, False)
            self.FileMenu.Enable(wx.ID_PAGE_SETUP, True)
            project_modified = self.CTR.ProjectTestModified() or viewer_is_modified
            self.FileMenu.Enable(wx.ID_SAVE, project_modified)
            MenuToolBar.EnableTool(wx.ID_SAVE, project_modified)
            self.FileMenu.Enable(wx.ID_SAVEAS, True)
            MenuToolBar.EnableTool(wx.ID_SAVEAS, True)
            self.FileMenu.Enable(wx.ID_CLOSE_ALL, True)
        else:
            self.FileMenu.Enable(wx.ID_CLOSE, False)
            self.FileMenu.Enable(wx.ID_PAGE_SETUP, False)
            self.FileMenu.Enable(wx.ID_PREVIEW, False)
            self.FileMenu.Enable(wx.ID_PRINT, False)
            MenuToolBar.EnableTool(wx.ID_PRINT, False)
            self.FileMenu.Enable(wx.ID_SAVE, False)
            self.FileMenu.Enable(wx.ID_FILE9, False)
            MenuToolBar.EnableTool(wx.ID_SAVE, False)
            self.FileMenu.Enable(wx.ID_SAVEAS, False)
            MenuToolBar.EnableTool(wx.ID_SAVEAS, False)
            self.FileMenu.Enable(wx.ID_CLOSE_ALL, False)

    def RefreshRecentProjectsMenu(self):
        try:
            txt = self.GetConfigEntry("RecentProjects", [])
            recent_projects = list(map(DecodeFileSystemPath, txt))
        except Exception:
            recent_projects = []

        while self.RecentProjectsMenu.GetMenuItemCount() > 0:
            item = self.RecentProjectsMenu.FindItemByPosition(0)
            self.RecentProjectsMenu.Remove(item)

        self.FileMenu.Enable(ID_FILEMENURECENTPROJECTS, len(recent_projects) > 0)
        for idx, projectpath in enumerate(recent_projects):
            text = u'&%d: %s' % (idx + 1, projectpath)

            item = self.RecentProjectsMenu.Append(wx.ID_ANY, text, '')
            self.Bind(wx.EVT_MENU, self.GenerateOpenRecentProjectFunction(projectpath), item)

    def GenerateOpenRecentProjectFunction(self, projectpath):
        def OpenRecentProject(event):
            if self.CTR is not None and not self.CheckSaveBeforeClosing():
                return

            self.OpenProject(projectpath)

        return OpenRecentProject

    def GenerateMenuRecursive(self, items, menu):
        for kind, infos in items:
            if isinstance(kind, list):
                text, Id = infos
                submenu = wx.Menu('')
                self.GenerateMenuRecursive(kind, submenu)
                menu.AppendMenu(Id, text, submenu)
            elif kind == wx.ITEM_SEPARATOR:
                menu.AppendSeparator()
            else:
                text, Id, _help, callback = infos
                AppendMenu(menu, help='', id=Id, kind=kind, text=text)
                if callback is not None:
                    self.Bind(wx.EVT_MENU, callback, id=Id)

    def RefreshEditorToolBar(self):
        IDEFrame.RefreshEditorToolBar(self)
        self.AUIManager.GetPane("EditorToolBar").Position(2)
        self.AUIManager.GetPane("StatusToolBar").Position(1)
        self.AUIManager.Update()

    def RefreshStatusToolBar(self):
        StatusToolBar = self.Panes["StatusToolBar"]
        StatusToolBar.ClearTools()
        StatusToolBar.SetMinSize(StatusToolBar.GetToolBitmapSize())

        if self.CTR is not None:

            for confnode_method in self.CTR.StatusMethods:
                if "method" in confnode_method and confnode_method.get("shown", True):
                    tool = StatusToolBar.AddTool(
                        wx.ID_ANY, confnode_method["name"],
                        GetBitmap(confnode_method.get("bitmap", "Unknown")),
                        confnode_method["tooltip"])
                    self.Bind(wx.EVT_MENU, self.GetMenuCallBackFunction(confnode_method["method"]), tool)

            StatusToolBar.Realize()
            self.AUIManager.GetPane("StatusToolBar").BestSize(StatusToolBar.GetBestSize()).Show()
        else:
            self.AUIManager.GetPane("StatusToolBar").Hide()
        self.AUIManager.GetPane("EditorToolBar").Position(2)
        self.AUIManager.GetPane("StatusToolBar").Position(1)
        self.AUIManager.Update()

    def RefreshEditMenu(self):
        IDEFrame.RefreshEditMenu(self)
        if self.FindFocus() == self.LogConsole:
            self.EditMenu.Enable(wx.ID_COPY, True)
            self.Panes["MenuToolBar"].EnableTool(wx.ID_COPY, True)

        if self.CTR is not None:
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected >= 0:
                    panel = self.TabsOpened.GetPage(selected)
                else:
                    panel = None
                if panel != self.LastPanelSelected:
                    for i in range(self.EditMenuSize, self.EditMenu.GetMenuItemCount()):
                        item = self.EditMenu.FindItemByPosition(self.EditMenuSize)
                        if item is not None:
                            if item.IsSeparator():
                                self.EditMenu.RemoveItem(item)
                            else:
                                self.EditMenu.Delete(item.GetId())
                    self.LastPanelSelected = panel
                    if panel is not None:
                        items = panel.GetConfNodeMenuItems()
                    else:
                        items = []
                    if len(items) > 0:
                        self.EditMenu.AppendSeparator()
                        self.GenerateMenuRecursive(items, self.EditMenu)
                if panel is not None:
                    panel.RefreshConfNodeMenu(self.EditMenu)
                else:
                    for i in range(self.EditMenuSize, self.EditMenu.GetMenuItemCount()):
                        item = self.EditMenu.FindItemByPosition(i)
                        if item is not None:
                            if item.IsSeparator():
                                self.EditMenu.RemoveItem(item)
                            else:
                                self.EditMenu.Delete(item.GetId())
                    self.LastPanelSelected = None
            else:
                selected = self.ActiveChild
                if selected:
                    panel = selected
                    window = panel.Children[0]
                else:
                    panel = None
                if panel != self.LastPanelSelected:
                    for i in range(self.EditMenuSize, self.EditMenu.GetMenuItemCount()):
                        item = self.EditMenu.FindItemByPosition(self.EditMenuSize)
                        if item is not None:
                            if item.IsSeparator():
                                self.EditMenu.Remove(item)
                            else:
                                self.EditMenu.Delete(item.GetId())
                    self.LastPanelSelected = panel
                    if panel is not None:
                        if not hasattr(window, 'GetConfNodeMenuItems'):
                            logger.debug(window)
                        items = window.GetConfNodeMenuItems()
                    else:
                        items = []
                    if len(items) > 0:
                        self.EditMenu.AppendSeparator()
                        self.GenerateMenuRecursive(items, self.EditMenu)
                if panel is not None:
                    if not hasattr(window, 'RefreshConfNodeMenu'):
                        logger.debug(window)
                    else:
                        window.RefreshConfNodeMenu(self.EditMenu)
                else:
                    for i in range(self.EditMenuSize, self.EditMenu.GetMenuItemCount()):
                        item = self.EditMenu.FindItemByPosition(i)
                        if item is not None:
                            if item.IsSeparator():
                                self.EditMenu.Remove(item)
                            else:
                                self.EditMenu.Delete(item.GetId())
                    self.LastPanelSelected = None
        self.MenuBar.Refresh()

    def RefreshAll(self):
        self.RefreshStatusToolBar()

    def GetMenuCallBackFunction(self, method):
        """ Generate the callbackfunc for a given CTR method"""

        def OnMenu(event):
            # Disable button to prevent re-entrant call
            event.GetEventObject().Disable()
            # Call
            getattr(self.CTR, method)()
            # Re-enable button
            event.GetEventObject().Enable()

        return OnMenu

    def GetConfigEntry(self, entry_name, default):
        dv = pickle.dumps(default, 0).decode()
        tt = self.Config.Read(entry_name, dv).encode()
        return pickle.loads(tt)

    def ResetConnectionStatusBar(self):
        for field in range(self.ConnectionStatusBar.GetFieldsCount()):
            if field > 1:  # ���°�ť�Ͱ汾�����
                self.ConnectionStatusBar.SetStatusText('', field)

    def ResetView(self):
        IDEFrame.ResetView(self)
        if self.CTR is not None:
            self.CTR.CloseProject()
        self.CTR = None
        self.Log.flush()
        if self.EnableDebug:
            self.DebugVariablePanel.SetDataProducer(None)
            self.ResetConnectionStatusBar()

    def RefreshConfigRecentProjects(self, projectpath, err=False):
        try:
            recent_projects = list(map(DecodeFileSystemPath,
                                       self.GetConfigEntry("RecentProjects", [])))
        except Exception:
            recent_projects = []
        if projectpath in recent_projects:
            recent_projects.remove(projectpath)
        if not err:
            recent_projects.insert(0, projectpath)
        txt = list(map(EncodeFileSystemPath, recent_projects[:MAX_RECENT_PROJECTS]))
        tt = pickle.dumps(txt, 0)
        # tt = str(txt)
        self.Config.Write("RecentProjects", tt)
        self.Config.Flush()

    def ResetPerspective(self):
        IDEFrame.ResetPerspective(self)
        self.RefreshStatusToolBar()

    def OnNewProjectMenu(self, event):
        logger.info('OnNewProjectMenu')
        if self.CTR is not None and not self.CheckSaveBeforeClosing():
            return

        try:
            try:
                defaultpath = DecodeFileSystemPath(self.Config.Read("lastopenedfolder").encode())
            except Exception:
                defaultpath = os.path.expanduser("~")

            dialog = wx.DirDialog(self, _("Choose an empty directory for new project"), defaultpath)
            if dialog.ShowModal() == wx.ID_OK:
                logger.info('OnNewProjectMenu')
                projectpath = dialog.GetPath()
                self.Config.Write("lastopenedfolder",
                                  EncodeFileSystemPath(os.path.dirname(projectpath)))
                logger.info('OnNewProjectMenu')
                self.Config.Flush()
                logger.info('OnNewProjectMenu')
                self.ResetView()
                logger.info('OnNewProjectMenu')
                ctr = ProjectController(self, self.Log)
                logger.info('OnNewProjectMenu')
                result = ctr.NewProject(projectpath)
                logger.info('OnNewProjectMenu')
                if not result:
                    self.CTR = ctr
                    self.Controler = self.CTR
                    logger.info('OnNewProjectMenu')
                    self.LibraryPanel.SetController(self.Controler)
                    logger.info('OnNewProjectMenu')
                    self.ProjectTree.Enable(True)
                    logger.info('OnNewProjectMenu')
                    self.PouInstanceVariablesPanel.SetController(self.Controler)
                    logger.info('OnNewProjectMenu')
                    self.RefreshConfigRecentProjects(projectpath)
                    if self.EnableDebug:
                        self.DebugVariablePanel.SetDataProducer(self.CTR)
                    logger.info('OnNewProjectMenu')
                    self.RefreshAfterLoad()
                    logger.info('OnNewProjectMenu')
                    IDEFrame.OnAddNewProject(self, event)
                    logger.info('OnNewProjectMenu')
                else:
                    self.ResetView()
                    self.ShowErrorMessage(result)
                logger.info('OnNewProjectMenu')
                self.RefreshAll()
                logger.info('OnNewProjectMenu')
                self._Refresh(TITLE, EDITORTOOLBAR, FILEMENU, EDITMENU)
                logger.info('OnNewProjectMenu')
            dialog.Destroy()
        except Exception:
            logger.error(traceback.format_exc())

    def OnOpenProjectMenu(self, event):
        if self.CTR is not None and not self.CheckSaveBeforeClosing():
            return

        try:
            defaultpath = DecodeFileSystemPath(self.Config.Read("lastopenedfolder"))
        except Exception:
            defaultpath = os.path.expanduser("~")

        dialog = wx.DirDialog(self, _("Choose a project"), defaultpath,
                              style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        if dialog.ShowModal() == wx.ID_OK:
            self.OpenProject(dialog.GetPath())
        dialog.Destroy()

    def OpenProject(self, projectpath):
        if os.path.isdir(projectpath):
            self.Config.Write("lastopenedfolder",
                              EncodeFileSystemPath(os.path.dirname(projectpath)))
            self.Config.Flush()
            self.ResetView()
            self.CTR = ProjectController(self, self.Log)
            self.CTR.SetAppFrame(self, self.Log)
            self.Controler = self.CTR
            result, err = self.CTR.LoadProject(projectpath)
            if not result:
                self.LibraryPanel.SetController(self.Controler)
                self.ProjectTree.Enable(True)
                self.PouInstanceVariablesPanel.SetController(self.Controler)
                if self.EnableDebug:
                    self.DebugVariablePanel.SetDataProducer(self.CTR)
                self.RefreshAfterLoad()
            else:
                self.ResetView()
                self.ShowErrorMessage(result)
            self.RefreshAll()
            self.SearchResultPanel.ResetSearchResults()
        else:
            self.ShowErrorMessage(_("\"%s\" folder is not a valid Beremiz project\n") % projectpath)
            err = True
        self.RefreshConfigRecentProjects(projectpath, err)
        self._Refresh(TITLE, EDITORTOOLBAR, FILEMENU, EDITMENU)

    def OnCloseProjectMenu(self, event):
        if self.CTR is not None and not self.CheckSaveBeforeClosing():
            return

        self.ResetView()
        self._Refresh(TITLE, EDITORTOOLBAR, FILEMENU, EDITMENU)
        self.RefreshAll()

    def RefreshAfterLoad(self):
        self._Refresh(PROJECTTREE, POUINSTANCEVARIABLESPANEL, LIBRARYTREE)

    def RefreshAfterSave(self):
        self.RefreshAll()
        self._Refresh(TITLE, FILEMENU, EDITMENU, PAGETITLES)

    def Save(self):
        for selected in self.ChildWindow():
            window = selected
            if selected and isinstance(selected.Children[0], (Viewer,
                                                              TextViewer,
                                                              ResourceEditor,
                                                              ConfigurationEditor,
                                                              DataTypeEditor)):
                window.Children[0].Save()

    def OnSaveProjectMenu(self, event):
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                window = self.TabsOpened.GetPage(selected)
                window.Save()
        else:
            for selected in self.ChildWindow():
                window = selected
                if selected and isinstance(selected.Children[0], (Viewer,
                                                                  TextViewer,
                                                                  ResourceEditor,
                                                                  ConfigurationEditor,
                                                                  DataTypeEditor)):
                    window.Children[0].Save()
        if self.CTR is not None:
            asyncio.get_event_loop().run_until_complete(self.CTR.SaveProject())
            self.RefreshAfterSave()

    def OnPackageProjectMenu(self, event):
        if self.CTR is not None:
            self.CTR.PackageProject()

    def OnSaveProjectAsMenu(self, event):
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                window = self.TabsOpened.GetPage(selected)
                window.SaveAs()
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], (Viewer,
                                                              TextViewer,
                                                              ResourceEditor,
                                                              ConfigurationEditor,
                                                              DataTypeEditor)):
                window = selected
                window.Children[0].SaveAs()
        if self.CTR is not None:
            self.CTR.SaveProjectAs()
            self.RefreshAfterSave()
            self.RefreshConfigRecentProjects(self.CTR.ProjectPath)

    def OnQuitMenu(self, event):
        self.Close(True)

    def OnHelpMenu(self, event):
        if sys.platform == 'win32':
            os.startfile("manual.chm")

    def OnAboutMenu(self, event):
        info = version.GetAboutDialogInfo()
        info.Name = self.title

        ShowAboutDialog(self, info)

    def OnProjectTreeItemBeginEdit(self, event):
        selected = event.GetItem()
        if self.ProjectTree.GetItemData(selected)["type"] == ITEM_CONFNODE:
            event.Veto()
        else:
            IDEFrame.OnProjectTreeItemBeginEdit(self, event)

    def OnProjectTreeRightUp(self, event):
        item = event.GetItem()
        item_infos = self.ProjectTree.GetItemData(item)

        if item_infos["type"] == ITEM_CONFNODE:
            confnode_menu = wx.Menu(title='')

            confnode = item_infos["confnode"]
            if confnode is not None:
                menu_items = confnode.GetContextualMenuItems()
                if menu_items is not None:
                    for text, helpstr, callback in menu_items:
                        item = confnode_menu.Append(wx.ID_ANY, text, helpstr)
                        self.Bind(wx.EVT_MENU, callback, item)
                else:
                    for name, XSDClass, helpstr in confnode.CTNChildrenTypes:
                        if not hasattr(XSDClass, 'CTNMaxCount') or not confnode.Children.get(name) \
                                or len(confnode.Children[name]) < XSDClass.CTNMaxCount:
                            item = confnode_menu.Append(wx.ID_ANY, _("Add") + " " + name, helpstr)
                            self.Bind(wx.EVT_MENU, self.GetAddConfNodeFunction(name, confnode), item)
            item = confnode_menu.Append(wx.ID_ANY, _("Delete"))
            self.Bind(wx.EVT_MENU, self.GetDeleteMenuFunction(confnode), item)

            self.PopupMenu(confnode_menu)
            confnode_menu.Destroy()

            event.Skip()
        elif item_infos["type"] == ITEM_RESOURCE:
            # prevent last resource to be delted
            parent = self.ProjectTree.GetItemParent(item)
            parent_name = self.ProjectTree.GetItemText(parent)
            if parent_name == _("Resources"):
                IDEFrame.OnProjectTreeRightUp(self, event)
        else:
            IDEFrame.OnProjectTreeRightUp(self, event)

    def OnProjectTreeItemActivated(self, event):
        selected = event.GetItem()
        item_infos = self.ProjectTree.GetItemData(selected)
        if item_infos["type"] == ITEM_CONFNODE:
            item_infos["confnode"]._OpenView()
            event.Skip()
        elif item_infos["type"] == ITEM_PROJECT:
            self.CTR._OpenView()
        else:
            IDEFrame.OnProjectTreeItemActivated(self, event)

    def ProjectTreeItemSelect(self, select_item):
        if select_item is not None and select_item.IsOk():
            item_infos = self.ProjectTree.GetItemData(select_item)
            if item_infos["type"] == ITEM_CONFNODE:
                item_infos["confnode"]._OpenView(onlyopened=True)
            elif item_infos["type"] == ITEM_PROJECT:
                self.CTR._OpenView(onlyopened=True)
            else:
                IDEFrame.ProjectTreeItemSelect(self, select_item)

    def GetProjectElementWindow(self, element, tagname):
        is_a_CTN_tagname = len(tagname.split("::")) == 1
        if is_a_CTN_tagname:
            confnode = self.CTR.GetChildByName(tagname)
            return confnode.GetView()
        else:
            return IDEFrame.GetProjectElementWindow(self, element, tagname)

    def SelectProjectTreeItem(self, tagname):
        if self.ProjectTree is not None:
            root = self.ProjectTree.GetRootItem()
            if root and root.IsOk():
                words = tagname.split("::")
                if len(words) == 1:
                    if tagname == "Project":
                        self.SelectedItem = root
                        self.ProjectTree.SelectItem(root)
                        self.ResetSelectedItem()
                    else:
                        return self.RecursiveProjectTreeItemSelection(
                            root,
                            [(word, ITEM_CONFNODE) for word in tagname.split(".")])
                elif words[0] == "R":
                    return self.RecursiveProjectTreeItemSelection(root, [(words[2], ITEM_RESOURCE)])
                elif not os.path.exists(words[0]):
                    IDEFrame.SelectProjectTreeItem(self, tagname)

    def GetAddConfNodeFunction(self, name, confnode=None):
        def AddConfNodeMenuFunction(event):
            wx.CallAfter(self.AddConfNode, name, confnode)

        return AddConfNodeMenuFunction

    def GetDeleteMenuFunction(self, confnode):
        def DeleteMenuFunction(event):
            wx.CallAfter(self.DeleteConfNode, confnode)

        return DeleteMenuFunction

    def AddConfNode(self, ConfNodeType, confnode=None):
        if self.CTR.CheckProjectPathPerm():
            ConfNodeName = "%s_0" % ConfNodeType
            if confnode is not None:
                confnode.CTNAddChild(ConfNodeName, ConfNodeType)
            else:
                self.CTR.CTNAddChild(ConfNodeName, ConfNodeType)
            self._Refresh(TITLE, FILEMENU, PROJECTTREE)

    def DeleteConfNode(self, confnode):
        if self.CTR.CheckProjectPathPerm():
            dialog = wx.MessageDialog(
                self,
                _("Really delete node '%s'?") % confnode.CTNName(),
                _("Remove %s node") % confnode.CTNType,
                wx.YES_NO | wx.NO_DEFAULT)
            if dialog.ShowModal() == wx.ID_YES:
                confnode.CTNRemove()
                del confnode
                self._Refresh(TITLE, FILEMENU, PROJECTTREE)
            dialog.Destroy()

    # -------------------------------------------------------------------------------
    #                        Highlights showing functions
    # -------------------------------------------------------------------------------

    def ShowHighlight(self, infos, start, end, highlight_type):
        config_name = self.Controler.GetProjectMainConfigurationName()
        if config_name is not None and infos[0] == ComputeConfigurationName(config_name):
            self.CTR._OpenView()
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected != -1:
                    viewer = self.TabsOpened.GetPage(selected)
                    viewer.AddHighlight(infos[1:], start, end, highlight_type)
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    viewer = selected
                    viewer.AddHighlight(infos[1:], start, end, highlight_type)
        else:
            IDEFrame.ShowHighlight(self, infos, start, end, highlight_type)

    def CloseTabsWithoutModel(self, refresh=True):
        """
        Args:
            refresh:
        """
        if USETAB:
            idxs = list(range(self.TabsOpened.GetPageCount()))
            idxs.reverse()
            for idx in idxs:
                window = self.TabsOpened.GetPage(idx)
                if window.HasNoModel():
                    self.TabsOpened.DeletePage(idx)
        else:
            for idx in self.ChildWindow():
                window = idx.Children[0]
                if not isinstance(window, Webview) and window.HasNoModel():
                    idx.Close()
        if refresh:
            self.RefreshEditor()

    def DeleteAllPages(self):
        """Function that fix difference in deleting all tabs between wx.Notebook
        and wx.aui.AUINotebook.
        """
        if USETAB:
            for dummy in range(self.TabsOpened.GetPageCount()):
                self.TabsOpened.DeletePage(0)
        else:
            for dummy in self.ChildWindow():
                if not isinstance(dummy.Children[0], Webview):
                    dummy.Close()
        self.RefreshTabCtrlEvent()

    def OnTest(self, event):
        """
        Args:
            event:
        """
        StartCoroutine(self.do_test, self)

    async def do_test(self):
        for ID in range(65535):
            if ID not in [wx.ID_EXIT, ]:
                logger.debug("test id:%d" % ID)
                wx.PostEvent(self, wx.CommandEvent(wx.EVT_MENU.typeId, ID))
                await asyncio.sleep(0.1)
        wx.PostEvent(self, wx.CommandEvent(wx.EVT_MENU.typeId, wx.ID_EXIT))

    async def test(self):
        prj = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'demo', 'progtest'))
        self.OpenProject(prj)
        self.CTR.CallMethod('_Build')
        ConnectorFactory('LOCAL://', self.CTR)
        self.Close()

    def OnCoilTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARCOIL)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_COIL)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_COIL)

    def OnContactTool(self, event):
        """
        Args:
            event:
        """
        if self.DrawingMode == FREEDRAWING_MODE:
            self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARCONTACT)
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected != -1:
                    if self.DrawingMode == FREEDRAWING_MODE:
                        self.TabsOpened.GetPage(selected).SetMode(MODE_CONTACT)
                    else:
                        self.TabsOpened.GetPage(selected).AddLadderContact()
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    if self.DrawingMode == FREEDRAWING_MODE:
                        selected.Children[0].SetMode(MODE_CONTACT)
                    else:
                        selected.Children[0].saveVari()
                        selected.Children[0].AddLadderContact()

    def OnCommentTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARCOMMENT)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_COMMENT)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_COMMENT)

    def OnVariableTool(self, event):
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARVARIABLE)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_VARIABLE)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_VARIABLE)

    def OnBlockTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARBLOCK)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_BLOCK)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_BLOCK)

    def OnConnectionTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARCONNECTION)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_CONNECTION)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_CONNECTION)

    def OnPowerRailTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARPOWERRAIL)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_POWERRAIL)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_POWERRAIL)

    def OnInitialStepTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARINITIALSTEP)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_INITIALSTEP)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_INITIALSTEP)

    def OnStepTool(self, event):
        """
        Args:
            event:
        """
        if self.GetDrawingMode() == FREEDRAWING_MODE:
            self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARSTEP)
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected != -1:
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        self.TabsOpened.GetPage(selected).SetMode(MODE_STEP)
                    else:
                        self.TabsOpened.GetPage(selected).AddStep()
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        selected.Children[0].SetMode(MODE_STEP)
                    else:
                        selected.Children[0].saveVari()
                        selected.Children[0].AddStep()

    def OnActionBlockTool(self, event):
        """
        Args:
            event:
        """
        if self.GetDrawingMode() == FREEDRAWING_MODE:
            self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARACTIONBLOCK)
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected != -1:
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        self.TabsOpened.GetPage(selected).SetMode(MODE_ACTION)
                    else:
                        self.TabsOpened.GetPage(selected).AddStepAction()
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        selected.Children[0].SetMode(MODE_ACTION)
                    else:
                        selected.Children[0].saveVari()
                        selected.Children[0].AddStepAction()

    def OnTransitionTool(self, event):
        """
        Args:
            event:
        """
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARTRANSITION)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_TRANSITION)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_TRANSITION)

    def OnDivergenceTool(self, event):
        """
        Args:
            event:
        """
        if self.GetDrawingMode() == FREEDRAWING_MODE:
            self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARDIVERGENCE)
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected != -1:
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        self.TabsOpened.GetPage(selected).SetMode(MODE_DIVERGENCE)
                    else:
                        self.TabsOpened.GetPage(selected).AddDivergence()
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        selected.Children[0].SetMode(MODE_DIVERGENCE)
                    else:
                        selected.Children[0].saveVari()
                        selected.Children[0].AddDivergence()

    def OnJumpTool(self, event):
        """
        Args:
            event:
        """
        if self.GetDrawingMode() == FREEDRAWING_MODE:
            self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARJUMP)
            if USETAB:
                selected = self.TabsOpened.GetSelection()
                if selected != -1:
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        self.TabsOpened.GetPage(selected).SetMode(MODE_JUMP)
                    else:
                        self.TabsOpened.GetPage(selected).AddJump()
            else:
                selected = self.ActiveChild
                if selected and isinstance(selected.Children[0], Viewer):
                    if self.GetDrawingMode() == FREEDRAWING_MODE:
                        selected.Children[0].SetMode(MODE_JUMP)
                    else:
                        selected.Children[0].saveVari()
                        selected.Children[0].AddJump()

    def setVers(self, current, tags):
        self.ConnectionStatusBar.SetStatusText(current, 1)

    def OpenDebugViewer(self, instance_category, instance_path, instance_type):
        openedidx = self.IsOpened(instance_type)
        new_window = None
        if openedidx is not None and isinstance(openedidx.Children[0], Viewer):
            window = openedidx
            if window.Children[0].Debug:
                window.Children[0].setDebug(None)
            else:
                window.Children[0].setDebug(instance_path)
            old_selected = self.ActiveChild
            if old_selected != openedidx:
                if old_selected:
                    old_selected.Children[0].ResetBuffer()
                openedidx.Show()
        elif instance_category in ITEMS_VARIABLE:
            if self.Controler.IsNumType(instance_type, True):
                self.AddDebugVariable(instance_path, True)
        else:
            bodytype = self.Controler.GetEditedElementBodyType(instance_type, True)
            win = wx.MDIChildFrame(self, -1, instance_type)
            if bodytype == "FBD":
                new_window = Viewer(win, instance_type, self, self.Controler, True, instance_path)
                new_window.RefreshScaling(False)
            elif bodytype == "LD":
                new_window = LD_Viewer(win, instance_type, self, self.Controler, True, instance_path)
                new_window.RefreshScaling(False)
            elif bodytype == "SFC":
                new_window = SFC_Viewer(win, instance_type, self, self.Controler, True, instance_path)
                new_window.RefreshScaling(False)
            else:
                new_window = TextViewer(win, instance_type, self, self.Controler, True, instance_path)
                new_window.SetTextSyntax(bodytype)
                if bodytype == "IL":
                    new_window.SetKeywords(IL_KEYWORDS)
                else:
                    new_window.SetKeywords(ST_KEYWORDS)
            win.Bind(wx.EVT_ACTIVATE, self.OnPouSelectedChanged)
            win.Bind(wx.EVT_CLOSE, new_window.onClose)
            win.Maximize()
            win.Show(True)
            if new_window is not None:
                if instance_category in [ITEM_FUNCTIONBLOCK, ITEM_PROGRAM]:
                    pou_type = self.Controler.GetEditedElementType(instance_type, True)[1].upper()
                    icon = GetBitmap(pou_type, bodytype)
                elif instance_category == ITEM_TRANSITION:
                    icon = GetBitmap("TRANSITION", bodytype)
                elif instance_category == ITEM_ACTION:
                    icon = GetBitmap("ACTION", bodytype)
        if new_window is not None:
            new_window.SetIcon(icon)
            self.AddPage(new_window, "")
            new_window.RefreshView()
            new_window.setDebug(instance_path)
            new_window.SetFocus()
            self.RefreshPageTitles()
        return new_window

    def RefreshEditorToolBar(self):
        menu = None
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            menu = None
            if selected != -1:
                window = self.TabsOpened.GetPage(selected)
                if isinstance(window, (Viewer, TextViewer)):
                    if not window.IsDebugging():
                        menu = self.Controler.GetEditedElementBodyType(window.GetTagName())
                    else:
                        menu = "debug"
        else:
            if self.ActiveChild and self.ActiveChild.Children and isinstance(self.ActiveChild.Children[0], Viewer):
                window = self.ActiveChild.Children[0]
                if isinstance(window, (Viewer, TextViewer)):
                    if not window.IsDebugging() and self.Controler:
                        menu = self.Controler.GetEditedElementBodyType(window.GetTagName())
                    else:
                        menu = "debug"
        if self.running:
            if menu is not None and menu != self.CurrentMenu:
                self.ResetEditorToolBar()
                self.CurrentMenu = menu
                self.CurrentEditorToolBar = []
                EditorToolBar = self.Panes["EditorToolBar"]
                if EditorToolBar:
                    for radio, modes, id, method, picture, help in self.EditorToolBarItems[menu]:
                        if modes & self.DrawingMode:
                            if radio or self.DrawingMode == FREEDRAWING_MODE:
                                EditorToolBar.AddRadioTool(id, 'label', GetBitmap(picture), wx.NullBitmap, help)
                            else:
                                EditorToolBar.AddTool(id, GetBitmap(picture), help)
                            self.Bind(wx.EVT_MENU, getattr(self, method), id=id)
                            self.CurrentEditorToolBar.append(id)
                    EditorToolBar.Realize()
                    self.AUIManager.GetPane("EditorToolBar").Show()
                    self.AUIManager.Update()
                    self.AUIManager.GetPane("EditorToolBar").BestSize(EditorToolBar.GetBestSize())
                    self.AUIManager.Update()
            elif menu is None:
                self.ResetEditorToolBar()
                self.CurrentMenu = menu
            self.ResetCurrentMode()

    def GetProjectElementWindow(self, element, tagname):
        """
        Args:
            element:
            tagname:
        """
        new_window = None
        if self.Controler.GetEditedElement(tagname) is not None:
            new_window = None
            if USETAB:
                win = self.TabsOpened
            else:
                win = wx.MDIChildFrame(self, -1, tagname)
            if element == ITEM_CONFIGURATION:
                new_window = ConfigurationEditor(win, tagname, self, self.Controler)
                new_window.SetIcon(GetBitmap("CONFIGURATION"))
            elif element == ITEM_RESOURCE:
                new_window = ResourceEditor(win, tagname, self, self.Controler)
                new_window.SetIcon(GetBitmap("RESOURCE"))
            elif element in [ITEM_POU, ITEM_TRANSITION, ITEM_ACTION]:
                bodytype = self.Controler.GetEditedElementBodyType(tagname)
                if bodytype == "FBD":
                    new_window = Viewer(win, tagname, self, self.Controler)
                    new_window.RefreshScaling(False)
                elif bodytype == "LD":
                    new_window = LD_Viewer(win, tagname, self, self.Controler)
                    new_window.RefreshScaling(False)
                elif bodytype == "SFC":
                    new_window = SFC_Viewer(win, tagname, self, self.Controler)
                    new_window.RefreshScaling(False)
                else:
                    new_window = TextViewer(win, tagname, self, self.Controler)
                    new_window.SetTextSyntax(bodytype)
                    if bodytype == "IL":
                        new_window.SetKeywords(IL_KEYWORDS)
                    else:
                        new_window.SetKeywords(ST_KEYWORDS)
                if element == ITEM_POU:
                    pou_type = self.Controler.GetEditedElementType(tagname)[1].upper()
                    icon = GetBitmap(pou_type, bodytype)
                elif element == ITEM_TRANSITION:
                    icon = GetBitmap("TRANSITION", bodytype)
                else:
                    icon = GetBitmap("ACTION", bodytype)
                new_window.SetIcon(icon)
            elif element == ITEM_DATATYPE:
                new_window = DataTypeEditor(win, tagname, self, self.Controler)
                new_window.SetIcon(GetBitmap("DATATYPE"))
            if not USETAB:
                new_window.RefreshView()
                win.Bind(wx.EVT_ACTIVATE, self.OnPouSelectedChanged)
                win.Bind(wx.EVT_CLOSE, new_window.onClose)
                win.Maximize()
                win.Show(True)

        return new_window

    def OniCoilTool(self, event):
        """
        Args:
            event:
        """
        if appchannel != 'alpha':
            raise Exception("not use")
        self.ResetToolToggle(ID_PLCOPENEDITOREDITORTOOLBARCOIL)
        if USETAB:
            selected = self.TabsOpened.GetSelection()
            if selected != -1:
                self.TabsOpened.GetPage(selected).SetMode(MODE_COIL)
        else:
            selected = self.ActiveChild
            if selected and isinstance(selected.Children[0], Viewer):
                selected.Children[0].SetMode(MODE_COIL)

        event.Skip()

    def OnOpenProjectMenu(self, event):
        if self.CTR is not None and not self.CheckSaveBeforeClosing():
            return

        try:
            defaultpath = DecodeFileSystemPath(self.Config.Read("lastopenedfolder"))
        except Exception:
            defaultpath = os.path.expanduser("~")

        dialog = wx.DirDialog(self, _("Choose a project"), defaultpath,
                              style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        if dialog.ShowModal() == wx.ID_OK:
            self.OpenProject(dialog.GetPath())
        dialog.Destroy()

    def InitEditorToolbarItems(self, ID_PLCOPENEDITOREDITORTOOLBARICOIL=None):
        """Initialize dictionary with lists of elements that need to be shown if
        POU in particular programming language is edited.
        """
        # Define behaviour of each Toolbar item according to current POU body type
        # Informations meaning are in this order:
        #  - Item is toggled
        #  - PLCOpenEditor mode where item is displayed (could be more then one)
        #  - Item id
        #  - Item callback function name
        #  - Item icon filename
        #  - Item tooltip text
        self.EditorToolBarItems = {
            "FBD": [(True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARMOTION, "OnMotionTool",
                     "move", _("Move the view")),
                    (True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARCOMMENT, "OnCommentTool",
                     "add_comment", _("Create a new comment")),
                    (True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARVARIABLE, "OnVariableTool",
                     "add_variable", _("Create a new variable")),
                    (True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARBLOCK, "OnBlockTool",
                     "add_block", _("Create a new block")),
                    (True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARCONNECTION, "OnConnectionTool",
                     "add_connection", _("Create a new connection"))],
            "LD": [(True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARMOTION, "OnMotionTool",
                    "move", _("Move the view")),
                   (True, FREEDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARCOMMENT, "OnCommentTool",
                    "add_comment", _("Create a new comment")),
                   (True, FREEDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARPOWERRAIL, "OnPowerRailTool",
                    "add_powerrail", _("Create a new power rail")),
                   (False, DRIVENDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARRUNG, "OnRungTool",
                    "add_rung", _("Create a new rung")),
                   (True, FREEDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARCOIL, "OnCoilTool",
                    "add_coil", _("Create a new coil")),
                   (True, FREEDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARICOIL, "OniCoilTool",
                    "add_icoil", _("Create a new icoil")),
                   (False, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARCONTACT, "OnContactTool",
                    "add_contact", _("Create a new contact")),
                   (False, DRIVENDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARBRANCH, "OnBranchTool",
                    "add_branch", _("Create a new branch")),
                   (True, FREEDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARVARIABLE, "OnVariableTool",
                    "add_variable", _("Create a new variable")),
                   (False, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARBLOCK, "OnBlockTool",
                    "add_block", _("Create a new block")),
                   (True, FREEDRAWING_MODE,
                    ID_PLCOPENEDITOREDITORTOOLBARCONNECTION, "OnConnectionTool",
                    "add_connection", _("Create a new connection"))],
            "SFC": [(True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARMOTION, "OnMotionTool",
                     "move", _("Move the view")),
                    (True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARCOMMENT, "OnCommentTool",
                     "add_comment", _("Create a new comment")),
                    (True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARINITIALSTEP, "OnInitialStepTool",
                     "add_initial_step", _("Create a new initial step")),
                    (False, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARSTEP, "OnStepTool",
                     "add_step", _("Create a new step")),
                    (True, FREEDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARTRANSITION, "OnTransitionTool",
                     "add_transition", _("Create a new transition")),
                    (False, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARACTIONBLOCK, "OnActionBlockTool",
                     "add_action", _("Create a new action block")),
                    (False, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARDIVERGENCE, "OnDivergenceTool",
                     "add_divergence", _("Create a new divergence")),
                    (False, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARJUMP, "OnJumpTool",
                     "add_jump", _("Create a new jump")),
                    (True, FREEDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARVARIABLE, "OnVariableTool",
                     "add_variable", _("Create a new variable")),
                    (True, FREEDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARBLOCK, "OnBlockTool",
                     "add_block", _("Create a new block")),
                    (True, FREEDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARCONNECTION, "OnConnectionTool",
                     "add_connection", _("Create a new connection")),
                    (True, FREEDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARPOWERRAIL, "OnPowerRailTool",
                     "add_powerrail", _("Create a new power rail")),
                    (True, FREEDRAWING_MODE,
                     ID_PLCOPENEDITOREDITORTOOLBARCONTACT, "OnContactTool",
                     "add_contact", _("Create a new contact"))],
            "ST": [],
            "IL": [],
            "debug": [(True, FREEDRAWING_MODE | DRIVENDRAWING_MODE,
                       ID_PLCOPENEDITOREDITORTOOLBARMOTION, "OnMotionTool",
                       "move", _("Move the view"))],
        }

    def OnNewProjectMenu(self, event):
        """
        Args:
            event:
        """
        if self.CTR is not None and not self.CheckSaveBeforeClosing():
            return

        try:
            defaultpath = DecodeFileSystemPath(self.Config.Read("lastopenedfolder").encode())
        except Exception:
            defaultpath = os.path.expanduser("~")
        logger.debug("OnNewProjectMenu")
        dialog = wx.DirDialog(self, _("Choose an empty directory for new project"), defaultpath)
        if dialog.ShowModal() == wx.ID_OK:
            projectpath = dialog.GetPath()
            logger.debug("OnNewProjectMenu")
            self.Config.Write("lastopenedfolder",
                              EncodeFileSystemPath(os.path.dirname(projectpath)))
            logger.debug("OnNewProjectMenu")
            self.Config.Flush()
            logger.debug("OnNewProjectMenu")
            self.ResetView()
            logger.debug("OnNewProjectMenu")
            ctr = ProjectController()
            logger.debug("OnNewProjectMenu")
            ctr.SetAppFrame(self, self.Log)
            logger.debug("OnNewProjectMenu")
            try:
                loop = asyncio.get_event_loop()
                result = loop.run_until_complete(ctr.NewProject(projectpath))
            except Exception:
                logger.error(traceback.format_exc())
            logger.debug("OnNewProjectMenu")
            if not result:
                self.CTR = ctr
                self.Controler = self.CTR
                logger.debug("OnNewProjectMenu")
                self.LibraryPanel.SetController(self.Controler)
                logger.debug("OnNewProjectMenu")
                self.ProjectTree.Enable(True)
                logger.debug("OnNewProjectMenu")
                self.PouInstanceVariablesPanel.SetController(self.Controler)
                logger.debug("OnNewProjectMenu")
                self.RefreshConfigRecentProjects(projectpath)
                if self.EnableDebug:
                    self.DebugVariablePanel.SetDataProducer(self.CTR)
                logger.debug("OnNewProjectMenu")
                self.RefreshAfterLoad()
                logger.debug("OnNewProjectMenu")
                IDEFrame.OnAddNewProject(self, event)
                logger.debug("OnNewProjectMenu")
            else:
                self.ResetView()
                self.ShowErrorMessage(result)
            logger.debug("OnNewProjectMenu")
            self.RefreshAll()
            logger.debug("OnNewProjectMenu")
            self._Refresh(TITLE, EDITORTOOLBAR, FILEMENU, EDITMENU)
            logger.debug("OnNewProjectMenu")
        dialog.Destroy()

    def __init_execute_path(self):
        if os.name == 'nt':
            # on windows, desktop shortcut launches Beremiz.py
            # with working dir set to mingw/bin.
            # then we prefix CWD to PATH in order to ensure that
            # commands invoked by build process by default are
            # found here.
            os.environ["PATH"] = os.getcwd() + ';' + os.environ["PATH"]
