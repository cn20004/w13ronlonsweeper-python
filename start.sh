#!/bin/bash
# RONLON 启动脚本
# 确保使用正确的端口 8009

cd /workspace/projects

# 设置端口环境变量
export PORT=8009

# 启动 Flask 应用
python app.py
