"""
  file: test_tutorial.py
author: simshadows <contact@simshadows.com>

This script is used to demonstrate the core ideas of how these autotest scripts work.
"""

from pytest import fixture

from utils import msxml_transform, pytest_common, XMLWrapper as XML

BASE_PATH = pytest_common(__name__, __file__)
RESOURCES_PATH = BASE_PATH / "./test_tutorial/"

XSLT_PATH = "D:\\git\\utility-scripting\\python-scripts-sample\\autotests\\test_tutorial.py"
INPUT_DATA_PATH = RESOURCES_PATH / "./data.xml"

@fixture
def input_xml():
    return XML.from_file(INPUT_DATA_PATH)

@fixture
def transform(input_xml):
    class XSLTUnderTest:
        __slots__ = ("result")
        def __call__(self):
            self.result = XML.from_etree(msxml_transform(XSLT_PATH, input_xml, {}))
    return XSLTUnderTest()

@fixture
def result(transform):
    return lambda: transform.result

def test_1(input_xml, transform, result):
    transform()

    assert result().count("/Foobar/Kekw[@xd = 'lmao']") == 1
    assert result().count("/Foobar/Kekw[@xd = 'rofl']") == 0
    assert result().count("/Foobar/MonkaS") == 3
    assert result().count("/Foobar/MonkaS[@abc = 'def']") == 0
    assert result().count("/Foobar/MonkaS/Inner") == 0

    ## Uncomment these two lines and run the test to see the output
    #print(result())
    #assert False

def test_2(input_xml, transform, result):
    input_xml.add_child("/Foobar", """
        <MonkaS abc="def">
            <Inner/>
        </MonkaS>
    """)

    transform()
    
    assert result().count("/Foobar/Kekw[@xd = 'lmao']") == 1
    assert result().count("/Foobar/Kekw[@xd = 'rofl']") == 0
    assert result().count("/Foobar/MonkaS") == 4
    assert result().count("/Foobar/MonkaS[@abc = 'def']") == 1
    assert result().count("/Foobar/MonkaS/Inner") == 1

    ## Uncomment these two lines and run the test to see the output
    #print(result())
    #assert False
