# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: cpu.py
@Time: 2023/04/03
@Desc: CPU 相关工具
"""
from multiprocessing import cpu_count

from core.constants.constant import PATH_CPU_CFS_PERIOD_US, PATH_CPU_CFS_QUOTA_US


def get_cpu_limit():
    try:
        with open(PATH_CPU_CFS_QUOTA_US) as fp:
            cfs_quota_us = int(fp.read())

        with open(PATH_CPU_CFS_PERIOD_US) as fp:
            cfs_period_us = int(fp.read())

        container_cpus = cfs_quota_us // cfs_period_us

        # For physical machine, the `cfs_quota_us` could be '-1'
        cpus = cpu_count() if container_cpus < 1 else container_cpus

    except Exception:
        cpus = cpu_count()

    return cpus
