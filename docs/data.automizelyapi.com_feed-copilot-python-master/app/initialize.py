# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: initialize.py
@Time: 2023/04/03
@Desc: 初始化
"""
import os
import subprocess
import sys
import warnings

import newrelic.agent
from configs.config_center import load_config, write_gcp_sa_credentials
from constants.constant import (
    COMMAND_GCLOUD_SDK_LOGIN_SA,
    ENV_NEW_RELIC_LICENSE_KEY,
    ENV_NEWRELIC_CONFIG_PATH,
    PATH_NEWRELIC_CONFIG,
)
from utils.log import LogUtil

sys.path.append("./app/")
warnings.filterwarnings("ignore")


def init_newrelic():
    """
    Initialize newrelic.
    """

    if license_key := os.environ.get(ENV_NEW_RELIC_LICENSE_KEY, None):
        config_path = os.environ.get(ENV_NEWRELIC_CONFIG_PATH, PATH_NEWRELIC_CONFIG)
        newrelic.agent.initialize(config_path)
        newrelic.agent.global_settings().license_key = license_key


def init_dependents():
    """
    Initialize dependents.
    """

    try:
        config_center_conf = load_config()
        write_gcp_sa_credentials(config_center_conf)
        subprocess.run(COMMAND_GCLOUD_SDK_LOGIN_SA)
    except Exception as e:
        LogUtil.error("Failed to activate gcloud service account: {}".format(repr(e)))
