"""Gateway initialization — NewRelic and GCP service account setup."""
import os
import subprocess
import warnings

import newrelic.agent

from core.configs.config_center import load_config, write_gcp_sa_credentials
from core.constants.constant import (
    COMMAND_GCLOUD_SDK_LOGIN_SA,
    ENV_NEW_RELIC_LICENSE_KEY,
    ENV_NEWRELIC_CONFIG_PATH,
    PATH_NEWRELIC_CONFIG,
)
from core.utils.log import LogUtil

warnings.filterwarnings("ignore")


def init_newrelic():
    """Initialize NewRelic agent with license key from environment."""
    if license_key := os.environ.get(ENV_NEW_RELIC_LICENSE_KEY, None):
        config_path = os.environ.get(ENV_NEWRELIC_CONFIG_PATH, PATH_NEWRELIC_CONFIG)
        newrelic.agent.initialize(config_path)
        newrelic.agent.global_settings().license_key = license_key


def init_dependents():
    """Initialize GCP service account and other dependents. Failures are logged, not raised."""
    try:
        config_center_conf = load_config()
        write_gcp_sa_credentials(config_center_conf)
        subprocess.run(COMMAND_GCLOUD_SDK_LOGIN_SA)
    except Exception as e:
        LogUtil.error("Failed to activate gcloud service account: {}".format(repr(e)))
