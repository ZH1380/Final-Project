# 网页检索运行说明（本实验新增）

> GitHub 仓库说明：本仓库只包含本人实现/修改的代码文件。`helpers.py`、`preprocess_image.py`、`preprocess_text.py`、`test.py`、`demo_data/`、`openclip.npz` 为课程提供，未放入本仓库；完整运行时请把这些文件放到同一目录。

本目录在原有 P4 模型代码上新增了三个文件：

- `app.py`：FastAPI 网页入口，启动时加载模型并编码 `demo_data` 的十条记录；
- `chart.py`：用 Matplotlib 画分数柱状图；
- `templates/index.html`：网页模板。

按本次作业要求没有创建 `build_db.py`，也没有 `gallery/` 目录。`app.py` 启动时会把 `demo_data/cases.json` 里的十条图文批量编码，图像/文本特征保存在内存中，之后查询直接复用。

## 安装依赖

```bash
python -m pip install -r requirements.txt
```

## 环境

Python 3.9 或更新版本；无需 GPU，无需联网。需要保留本目录中的 `openclip.npz` 和 `demo_data/`，否则模型或演示数据无法加载。

**GitHub 说明**：`openclip.npz` 约 584 MB，超过 GitHub 普通仓库上传限制，因此轻量代码包中没有它；本地运行时请从课程原始 `project4-学生版.zip` 解压后把 `openclip.npz` 放回本目录。根目录 `data.csv`（约 22 MB）仅用于保留完整数据来源，也不需要上传 GitHub。

## 检查模型

```bash
python -B test.py --check
```

预期看到图像/文本特征与教师 FP32 参考一致、对称损失有限、十个精选案例全部 PASS。

## 启动网页

```bash
python app.py
```

或：

```bash
python -m uvicorn app:app --reload
```

浏览器打开：

```
http://127.0.0.1:8000
```

## 页面功能

- 输入文字 → 文搜图：显示 Top-3 图片与分数，并显示按数据库行号 01～10 排列的柱状图；
- 上传图片 → 图搜文：显示刚上传的查询图片、Top-3 文本与分数，并显示柱状图。

上传图片时必须先选择文件再点“图搜文”。图搜文完成后，`uploads/` 中的临时文件会被删除；网页显示的查询图片来自内存中的 base64 数据。

## 示例图片

`demo_data/images/` 中放着十张演示图片。如果文件选择框没有打开到该目录，可以在地址栏粘贴：

```
<项目目录>\demo_data\images
```

## 运行时生成

- `uploads/`：上传图片的临时目录；
- `static/charts/`：每次搜索生成的柱状图 PNG。

这两个目录由 `app.py` 自动创建。
