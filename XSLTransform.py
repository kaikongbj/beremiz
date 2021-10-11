#!/usr/bin/env python
# -*- coding: utf-8 -*-
# This file is part of Beremiz.
# See COPYING file for copyrights details.

from lxml import etree


class XSLTransform(object):
    """a class to handle XSLT queries on project and libs"""

    def __init__(self, xsltpath, xsltext):
        # parse and compile. "beremiz" arbitrary namespace for extensions
        """
        Args:
            xsltpath:
            xsltext:
        """
        self.xslt = etree.XSLT(
            etree.parse(
                xsltpath,
                etree.XMLParser(remove_comments=True)),
            extensions={("beremiz", name): call for name, call in xsltext})

    def transform(self, root, **kwargs):
        """
        Args:
            root:
            **kwargs:
        """
        res = self.xslt(root, **{k: etree.XSLT.strparam(v) for k, v in list(kwargs.items())})
        # print(self.xslt.error_log)
        return res

    def get_error_log(self):
        return self.xslt.error_log
