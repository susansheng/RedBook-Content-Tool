# -*- coding: utf-8 -*-
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IS_VERCEL = os.environ.get("VERCEL", False)

# Vercel 环境使用 /tmp（可写但不持久），本地使用 data/
if IS_VERCEL:
    DATA_DIR = "/tmp"
else:
    DATA_DIR = os.path.join(BASE_DIR, "data")

DATABASE_PATH = os.path.join(DATA_DIR, "redbook.db")

# Flask 配置
SECRET_KEY = "redbook-content-tool-2026"
DEBUG = not IS_VERCEL
PORT = 5002
