#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This file is part of Beremiz, a Integrated Development Environment for
# programming IEC 61131-3 automates supporting plcopen standard and CanFestival.
#
# Copyright (C) 2007: Edouard TISSERANT and Laurent BESSARD
# Copyright (C) 2017: Andrey Skvortsov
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

# Package initialisation
import os
import sys

from . import PYRO_dialog
from . import WAMP_dialog
from .ConnectorBase import ConnectorBase
from .PYRO import PYRO_connector_factory
from .WAMP import WAMP_connector_factory

_base_path = os.path.dirname(__file__)
sys.path.append(_base_path)
connectors_packages = ["PYRO", "WAMP"]

connectors = {"PYRO": (PYRO_connector_factory, PYRO_dialog), "WAMP": (WAMP_connector_factory, WAMP_dialog)}


def _GetLocalConnectorClassFactory(name):
    """
    Args:
        name:
    """
    return lambda: getattr(connectors[name][0])




_dialogs_imported = False
per_URI_connectors = None
schemes = None


# lazy import of connectors dialogs, only if used
def _Import_Dialogs():
    global per_URI_connectors, schemes, _dialogs_imported
    if not _dialogs_imported:
        _dialogs_imported = True
        per_URI_connectors = {}
        schemes = []
        for con_name in connectors_packages:
            module = connectors[con_name][1]

            for scheme in module.Schemes:
                per_URI_connectors[scheme] = getattr(module, con_name + '_dialog')
                schemes += [scheme]


def ConnectorFactory(uri, confnodesroot, **kwargs):
    """Return a connector corresponding to the URI or None if cannot connect to
    URI

    Args:
        uri:
        confnodesroot:
    """
    _scheme = uri.split("://")[0].upper()

    # commented code to enable for MDNS:// support
    # _scheme, location = uri.split("://")
    # _scheme = _scheme.upper()

    if _scheme == "LOCAL":
        # naming = Pyro_naming()

        # Local is special case
        # pyro connection to local runtime
        # started on demand, listening on random port
        scheme = "PYRO"
        runtime_port = confnodesroot.AppFrame.StartLocalRuntime(
            taskbaricon=True)
        uri = "PYROLOC://127.0.0.1:" + str(runtime_port)

    # commented code to enable for MDNS:// support
    # elif _scheme == "MDNS":
    #     try:
    #         from zeroconf import Zeroconf
    #         r = Zeroconf()
    #         i = r.get_service_info(zeroconf_service_type, location)
    #         if i is None:
    #             raise Exception("'%s' not found" % location)
    #         ip = str(socket.inet_ntoa(i.address))
    #         port = str(i.port)
    #         newlocation = ip + ':' + port
    #         confnodesroot.logger.write(_("'{a1}' is located at {a2}\n").format(a1=location, a2=newlocation))
    #         location = newlocation
    #         # not a bug, but a workaround against obvious downgrade attack
    #         scheme = "PYROS"
    #         r.close()
    #     except Exception:
    #         confnodesroot.logger.write_error(_("MDNS resolution failure for '%s'\n") % location)
    #         confnodesroot.logger.write_error(traceback.format_exc())
    #         return None

    elif _scheme in connectors.keys():
        scheme = _scheme
    elif _scheme[-1] == 'S' and _scheme[:-1] in connectors.keys():
        scheme = _scheme[:-1]
    else:
        return None

    # import module according to uri type and get connector specific baseclass
    # first call to import the module,
    # then call with parameters to create the class
    connector_specific_class = connectors[scheme][0]

    if connector_specific_class is None:
        return None

    # new class inheriting from generic and specific connector base classes
    return connector_specific_class(uri, confnodesroot, **kwargs)


def EditorClassFromScheme(scheme):
    """
    Args:
        scheme:
    """
    _Import_Dialogs()
    return per_URI_connectors.get(scheme, None)


def ConnectorSchemes():
    _Import_Dialogs()
    return schemes
