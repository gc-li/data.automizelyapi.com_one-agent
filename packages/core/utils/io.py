# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: io.py
@Time: 2023/04/04
@Desc: IO 相关工具
"""
import json
import os
import pickle

import yaml


def read_txt(path, return_list=False):
    """Read the content of a text file.

    Args:
        path (str): The path to the text file.
        return_list (bool, optional): Whether to return the content as a list. Defaults to False.

    Returns:
        str | list: The content of the text file.
    """

    f = open(path, "r", encoding="utf-8")
    if return_list:
        content = []
        for line in f.readlines():
            content.append(line.strip())
    else:
        content = f.read()
    f.close()

    return content


def read_yaml(path):
    """Read the content of a yaml file.

    Args:
        path (str): The path to the yaml file.

    Returns:
        object: The content of the yaml file.
    """

    with open(path, "r", encoding="utf-8") as stream:
        content = yaml.safe_load(stream)

    return content


def load_json(path):
    """Load JSON data from a file.

    Args:
        path (str): The path to the JSON file.

    Returns:
        object: The loaded JSON data.
    """

    with open(path, "r") as f:
        data = json.load(f)

    return data


def write_json(data, path):
    """Write JSON data to a file.

    Args:
        data (obj): The JSON data to be written.
        path (str): The path to the JSON file.
    """

    if not os.path.exists(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    with open(path, "w") as f:
        json.dump(data, f)


def load_pickle(path):
    """Load pickle data from a file.

    Args:
        path (str): The path to the pickle file.

    Returns:
        object: The loaded pickle data.
    """

    with open(path, "rb") as f:
        data = pickle.load(f)

    return data
