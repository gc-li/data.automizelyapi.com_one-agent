# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: main.py
@Time: 2023/04/03
@Desc: 主函数
"""
import os
import sys

import uvicorn
from fastapi import FastAPI
from routers import (
    chat_router,
    feedback_router,
    recommend_router,
    session_router,
    whoami_router,
)

sys.path.append("./app/")

app = FastAPI()
app.include_router(whoami_router.router)
app.include_router(chat_router.router)
app.include_router(session_router.router)
app.include_router(feedback_router.router)
app.include_router(recommend_router.router)


@app.on_event("startup")
async def startup_log():
    from configs.config import (
        AIGC_URL,
        APP_ENV,
        DIFY_BASE_URL,
        GCS_BUCKET,
        GCS_PROJECT,
        LANGFUSE_BASE_URL,
        PRODUCT_LISTINGS_BASE_URL,
        PRODUCTS_CENTER_BASE_URL,
    )
    from utils.log import LogUtil

    LogUtil.info(
        "App started: APP_ENV={}, GCS_PROJECT={}, GCS_BUCKET={}, "
        "LANGFUSE_BASE_URL={}, AIGC_URL={}, DIFY_BASE_URL={}, "
        "PRODUCT_LISTINGS_BASE_URL={}, PRODUCTS_CENTER_BASE_URL={}".format(
            APP_ENV,
            GCS_PROJECT,
            GCS_BUCKET,
            LANGFUSE_BASE_URL,
            AIGC_URL,
            DIFY_BASE_URL,
            PRODUCT_LISTINGS_BASE_URL,
            PRODUCTS_CENTER_BASE_URL,
        )
    )


if __name__ == "__main__":
    port = int(os.environ.get("SERVER_PORT", 9080))
    uvicorn.run(app="main:app", host="127.0.0.1", port=port, reload=True, access_log=False)
