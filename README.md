# 人脸识别联调 Demo（FastAPI）

## 项目简介

这是一个基于 `FastAPI` 的人脸识别联调示例项目，提供视频流展示、实时识别结果查询、历史记录查询以及环境传感器数据接口。前端页面由后端静态托管，可直接在浏览器中查看联调效果。

## 主要功能

- 提供 MJPEG 视频流接口：`/video_feed`
- 提供识别结果更新接口：`/update_recognition`
- 提供实时识别结果查询接口：`/get_results`
- 提供最近识别历史查询接口：`/get_history`
- 提供环境传感器快照接口：`/get_sensors`
- 内置 SQLite 历史记录存储（`face_history.db`）
- 附带 `mock_sensor.py` 用于模拟上报数据，便于联调测试

## 项目结构（核心文件）

- `main.py`：FastAPI 服务入口，接口与静态页面挂载
- `index.html`：前端展示页面（视频流、识别结果、历史与传感器卡片）
- `mock_sensor.py`：模拟数据上报脚本
- `requirements.txt`：Python 依赖列表
- `test.mp4`：本地视频流测试文件（需自行准备）

## 环境要求

- Python 3.9 及以上（推荐 3.10+）
- pip

## 安装依赖

在项目根目录执行：

```bash
pip install -r requirements.txt
```

## 如何运行

### 1) 启动后端服务

```bash
python main.py
```

服务默认监听：`http://127.0.0.1:8080`

### 2) 打开前端页面

后端启动后，在浏览器访问：

[`http://127.0.0.1:8080`](http://127.0.0.1:8080)

### 3) （可选）启动模拟上报脚本

新开一个终端，在项目根目录执行：

```bash
python mock_sensor.py
```

## 常见说明

- 若视频区域无画面，请确认项目根目录存在 `test.mp4`。
- 历史记录基于 `face_history.db` 自动创建与写入。
- 首次启动时若无上报数据，实时结果与历史记录为空属于正常现象。
