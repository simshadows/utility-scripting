"""
  file: xml.py
author: simshadows <contact@simshadows.com>
"""

from inspect import isclass

from utils.xml_lowlevel import msxml_transform as lowlevel_transform
from utils.xml_wrapper import XMLWrapper

def msxml_transform(xslt_filepath, xml_data, params):
    assert isinstance(xslt_filepath, str) and (len(xslt_filepath) > 0)
    assert isinstance(xml_data, XMLWrapper)
    assert isinstance(params, dict)

    new_params = {}
    for k, v in params.items():
        if not (isinstance(k, str) and (len(k) != 0)):
            raise TypeError("'params' keys must be non-empty strings.")
        if ("'" in k) or ('"' in k):
            raise TypeError("'params' keys must not contain quotes.")
        
        if isinstance(v, str):
            new_params[k] = v
        elif isinstance(v, int):
            # I'm not yet decided on whether I think params should cast implicitly to int.
            raise NotImplementedError("'params' dict values of type 'int' are not allowed at this time.")
        elif isinstance(v, float):
            # I'm not yet decided on whether I think params should cast implicitly to float.
            # It's riskier than int because of floating point precision issues.
            raise NotImplementedError("'params' dict values of type 'float' are not allowed at this time.")
        elif isinstance(v, XMLWrapper):
            new_params[k] = v.get_lxml_etree()
        else:
            raise NotImplementedError(f"'params' dict values of type {type(v)} are not supported.")

    return lowlevel_transform(xslt_filepath, xml_data.get_lxml_etree(), new_params)
