# !/usr/bin/env python
# encoding: utf-8
"""
@File: config_center.py
@Desc: Configuration center - GCP config loading with graceful degradation
"""
import json

from core.constants.constant import CC_APP_NAME, CC_GCP_SA, PATH_GCP_SA_CREDENTIALS
from core.utils.io import write_json
from core.utils.log import LogUtil


def load_config():
    """Load configuration from config center.

    Returns:
        dict: Configuration dict. Returns empty dict if config center
              is unavailable (e.g., local development without network).
    """
    try:
        from config_center import ConfigLoader

        loader = ConfigLoader.default()
        config = loader.load()
        LogUtil.info("app.name is {}".format(config.get(CC_APP_NAME, "default")))
        return config
    except Exception as e:
        LogUtil.warning("Config center unavailable, using empty config: {}".format(repr(e)))
        return {}


def write_gcp_sa_credentials(config):
    """Write GCP service account credentials to local.

    Args:
        config (dict): Configs from config center.
    """
    gcp_sa = config.get(CC_GCP_SA)
    if gcp_sa:
        gcp_sa_credentials = json.loads(gcp_sa)
        if gcp_sa_credentials:
            write_json(gcp_sa_credentials, PATH_GCP_SA_CREDENTIALS)


config_center_conf = load_config()
