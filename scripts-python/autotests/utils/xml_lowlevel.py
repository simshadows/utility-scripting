"""
  file: xml_lowlevel.py
author: simshadows <contact@simshadows.com>
"""

from copy import deepcopy

import win32com.client
from lxml import etree

__MSXML_DOMDOC_PROGID = "Msxml2.DOMDocument.6.0"
__MSXML_FTDOMDOC_PROGID = "Msxml2.FreeThreadedDOMDocument.6.0"
__MSXML_XSLTEMPLATE_PROGID = "Msxml2.XSLTemplate.6.0"

# Never grant these privileges to potentially untrustworthy data.
def __msxml__set_privileges_for_trusted_xslt(com):
    #setattr(com, "async", False)
    com.validateOnParse = False
    com.resolveExternals = True
    com.setProperty("ProhibitDTD", False)
    com.setProperty("AllowXsltScript", True)
    com.setProperty("AllowDocumentFunction", True)

def __msxml__load(com, filepath_or_etree):
    if isinstance(filepath_or_etree, etree.ElementTree):
        success = com.loadXML(etree.tostring(filepath_or_etree).decode())
    elif isinstance(filepath_or_etree, str):
        success = com.load(filepath_or_etree)
    else:
        raise RuntimeError(f"Unexpected type {type(filepath_or_etree)}")

    if not success:
        error = com.parseError
        raise TypeError(f"XML parsing error at line {error.line}: {error.reason}")

def __dummy_wrap(etree_obj):
    inner_xml = etree.tostring(etree_obj.getroot()).decode()
    wrapper_xml = f"<Wrap>{inner_xml}</Wrap>"
    return etree.ElementTree(etree.fromstring(wrapper_xml))

def read_file(filepath):
    with open(filepath, "r") as f:
        return etree.parse(f)

def msxml_transform(xslt_filepath, xml_data_etree, params):
    assert isinstance(params, dict)

    com_xslt = win32com.client.Dispatch(__MSXML_FTDOMDOC_PROGID)
    com_data = win32com.client.Dispatch(__MSXML_DOMDOC_PROGID)
    #setattr(com_xslt, "async", False)
    #setattr(com_data, "async", False)

    __msxml__set_privileges_for_trusted_xslt(com_xslt)

    __msxml__load(com_xslt, xslt_filepath)
    __msxml__load(com_data, xml_data_etree)

    com_template = win32com.client.Dispatch(__MSXML_XSLTEMPLATE_PROGID)
    com_template.stylesheet = com_xslt
    processor = com_template.createProcessor()
    processor.input = com_data

    avoid_gc = []
    for param_key, v in params.items():
        assert isinstance(param_key, str)
        assert isinstance(v, str) or isinstance(v, etree.ElementTree)
        if isinstance(v, str):
            processor.addParameter(param_key, v, "")
        elif isinstance(v, etree.ElementTree):
            com_param = win32com.client.Dispatch(__MSXML_FTDOMDOC_PROGID)
            wrapped_etree = __dummy_wrap(v)
            __msxml__load(com_param, wrapped_etree)
            node_list = com_param.selectNodes("/*")
            processor.addParameter(param_key, node_list, "")
            avoid_gc.append(com_param)
            avoid_gc.append(node_list)
        else:
            raise RuntimeError(f"Unexpected type {type(v)}")

    processor.transform()

    result = processor.output
    return etree.fromstring(result)

def prettyprint(node):
    return etree.tostring(node, pretty_print=True).decode()

def xpath_replace_values(root, xpath, new_inner, *, num_expected_changes):
    if isinstance(new_inner, int):
        new_inner = str(new_inner)

    nodes = root.xpath(xpath)
    if len(nodes) != num_expected_changes:
        raise ValueError(f"XPath expected {num_expected_changes} nodes. Instead got {len(nodes)}.\n\nXPath: {xpath}")

    for node in nodes:
        if isinstance(node, etree.Element):
            node.text = new_inner
            for child in list(node):
                node.remove(child)
        elif isinstance(node, etree._ElementUnicodeResult) and node.is_attribute:
            if f"@{node.attrname}" not in xpath:
                raise ValueError(f"The attribute name is not directly found in the XPath. Your XPath probably works fine, but it should be simplified.\n\nAttribute found: {node.attrname}\n\nXPath: {xpath}")
            node.getparent().set(node.attrname, new_inner)
        else:
            raise RuntimeError(f"XPath resulted in unexpected type `{type(node)}`.")

def xpath_remove(root, xpath, *, num_expected_removals, namespaces=None):
    nodes = root.xpath(xpath, namespaces=namespaces)
    if len(nodes) != num_expected_removals:
        raise ValueError(f"XPath expected {num_expected_removals} nodes. Instead got {len(nodes)}.\n\nXPath: {xpath}")

    for node in list(nodes):
        parent = node.getparent()
        if parent is None:
            raise NotImplementedError("Can't remove nodes without a parent yet.")
        
        if isinstance(node, etree._Element):
            parent.remove(node)
        elif isinstance(node, etree._ElementUnicodeResult) and node.is_attribute:
            del parent.attrib[node.attrname]
        else:
            raise NotImplementedError("Unhandled case.")

def xpath_add_child_element(root, xpath, new_inner, *, num_expected_changes, namespaces=None):
    if isinstance(new_inner, str):
        new_inner = etree.fromstring(new_inner)

    nodes = root.xpath(xpath, namespaces=namespaces)
    if len(nodes) != num_expected_changes:
        raise ValueError(f"XPath expected {num_expected_changes} nodes. Instead got {len(nodes)}.\n\nXPath: {xpath}")
    
    for node in nodes:
        node.append(deepcopy(new_inner))

def xpath_add_attribute(root, xpath, key, value, *, num_expected_changes):
    assert isinstance(key, str)
    assert isinstance(value, str)
    nodes = root.xpath(xpath)
    if len(nodes) != num_expected_changes:
        raise ValueError(f"XPath expected {num_expected_changes} nodes. Instead got {len(nodes)}.\n\nXPath: {xpath}")
    
    for node in nodes:
        node.set(key, value)

def xpath_assert_count(root, xpath, num_expected):
    nodes = root.xpath(xpath)
    if len(nodes) != num_expected:
        raise AssertionError(f"Test failed.\n\nXPath expected {num_expected} nodes. Instead got {len(nodes)}.\n\nXPath: {xpath}")
