"""
  file: xml_wrapper.py
author: simshadows <contact@simshadows.com>
"""

from copy import deepcopy

from lxml import etree

from utils.xml_lowlevel import (
    prettyprint,
    xpath_replace_values,
    xpath_remove,
    xpath_add_child_element,
    xpath_add_attribute,
)

class XMLWrapper:
    __slots__ = ("_etree_root", "_namespaces")

    def __init__(self, str_or_etree):
        if isinstance(str_or_etree, str):
            e = etree.fromstring(str_or_etree)
        else:
            e = deepcopy(str_or_etree)

        assert isinstance(e, etree.ElementTree) or isinstance(e, etree.Element)

        self._etree_root = e
        self._namespaces = None
    
    @classmethod
    def from_str(cls, s):
        assert isinstance(s, str)
        return cls(s)
    
    @classmethod
    def from_etree(cls, e):
        assert isinstance(e, etree.ElementTree) or isinstance(e, etree.Element)
        return cls(e)
    
    @classmethod
    def from_file(cls, filepath):
        with open(filepath, "r") as f:
            return cls(etree.parse(f))
    
    def __str__(self):
        return prettyprint(self._etree_root)
    
    def add_namespace(self, prefix, uri):
        assert isinstance(prefix, str) and (len(prefix) > 0)
        assert isinstance(uri, str) and (len(uri) > 0)
        if self._namespaces is None:
            self._namespaces = {}
        self._namespaces[prefix] = uri
    
    def count(self, xpath):
        """Count matches of the XPath."""
        return len(self._etree_root.xpath(xpath))
    
    def add_child(self, xpath, new_child, *, num_expected_changes=1):
        """Add a child element to all matches of the XPath."""
        assert isinstance(new_child, str) or isinstance(new_child, etree.Element)
        xpath_add_child_element(
            self._etree_root,
            xpath,
            new_child,
            num_expected_changes=num_expected_changes,
            namespaces=self._namespaces,
        )
    
    def add_attribute(self, xpath, attr_name, attr_value, *, num_expected_changes=1):
        """Add an attribute to all matches of the XPath."""
        xpath_add_attribute(self._etree_root, xpath, attr_name, attr_value, num_expected_changes=num_expected_changes)
    
    def replace(self, xpath, new_text, *, num_expected_changes=1):
        """Replace text nodes and attribute text for all matches of the XPath."""
        xpath_replace_values(self._etree_root, xpath, new_text, num_expected_changes=num_expected_changes)
    
    def remove(self, xpath, *, num_expected_changes=1):
        """Remove elements and attributes that match the XPath."""
        xpath_remove(self._etree_root, xpath, num_expected_removals=num_expected_changes, namespaces=self._namespaces)
    
    def get_lxml_etree(self):
        """Get a deep-copy of the lxml etree object."""
        return deepcopy(self._etree_root)
    
    def xpath_to_debugging_str(self, xpath):
        """Execute an XPath query and return an arbitrarily-formatted human-readable string, suitable for logging or print-statement debugging."""
        return "\n\n".join(prettyprint(element) for element in self._lowlevel_xpath(xpath))

    def _lowlevel_xpath(self, xpath):
        """Runs the lxml xpath() method."""
        assert isinstance(xpath, str) and (len(xpath.strip()) > 0)
        return self._etree_root.xpath(xpath, namespaces=self._namespaces)
