import typing
from os import chdir, walk
from pathlib import Path
from typing import List, TYPE_CHECKING
import typing as t
from importlib import import_module
from importlib import import_module as im
import importlib
import importlib as il

import numpy as np
import pandas
from numpy.random import sample

from . import foo
from .foo import bar

x = 1
if x > 0:
    import httpx
elif x < 0:
    from baz import Bar
else:
    import foobar

import barfoo as bf
from randomizer import random

if TYPE_CHECKING:
    import mypy_boto3_s3

if typing.TYPE_CHECKING:
    import mypy_boto3_sagemaker

if t.TYPE_CHECKING:
    import mypy_boto3_sagemaker2

try:
    import click
except:
    import not_click


def func():
    import module_in_func


class MyClass:
    def __init__(self):
        import module_in_class

import_module("patito")
importlib.import_module("polars")
im("uvicorn")
import_module("http.server")
il.import_module("xml.etree.ElementTree")

if TYPE_CHECKING:
    import only_for_type_checking
elif x > 1:
    import in_elif_branch
else:
    import in_else_branch
