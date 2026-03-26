# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: config_center.py
@Time: 2023/04/03
@Desc: 配置中心
"""
import json

from config_center import ConfigLoader
from constants.constant import CC_APP_NAME, CC_GCP_SA, PATH_GCP_SA_CREDENTIALS
from utils.io import write_json
from utils.log import LogUtil


def load_config():
    loader = ConfigLoader.default()
    config = loader.load()
    LogUtil.info("app.name is {}".format(config.get(CC_APP_NAME, "default")))

    return config


def write_gcp_sa_credentials(config):
    """Write GCP service account credentials to local.

    Args:
        config (dict): Configs in config center.
    """

    gcp_sa_credentials = json.loads(config[CC_GCP_SA])
    if gcp_sa_credentials:
        write_json(gcp_sa_credentials, PATH_GCP_SA_CREDENTIALS)


config_center_conf = load_config()
