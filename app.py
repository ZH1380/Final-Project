from pathlib import Path
import base64
import json
import uuid
from typing import Optional

import numpy as np
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape

from chart import make_score_chart
from clip import CLIP

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "demo_data"
CHARTS = ROOT / "static" / "charts"
UPLOADS = ROOT / "uploads"
CHARTS.mkdir(parents=True, exist_ok=True)
UPLOADS.mkdir(parents=True, exist_ok=True)

model = CLIP()                                          #加载模型一次，后面复用

with (DATA / "cases.json").open(encoding="utf-8") as f:
    gallery = json.load(f)["gallery"]                   #十条图文

records = []                                            #存img文件名和text
img_paths = []                                          #存图片路径，便于批量编码
texts = []                                              #存文本，便于批量编码

for row in gallery:
    records.append({
        "img": Path(row["image"]).name,                 #网页只显示文件名
        "text": row["text"],                            #完整caption + headline
        "article_id": row.get("article_id", ""),
        "url": row.get("url", ""),
    })
    img_paths.append(DATA / row["image"])
    texts.append(row["text"])

img_batch = np.concatenate([model.preprocess_image(p) for p in img_paths], axis=0)
img_features = model.image_encoder(img_batch)           #(10,512)
text_features = model.text_encoder(model.preprocess_text(texts))   #(10,512)

env = Environment(
    loader=FileSystemLoader(str(ROOT / "templates")),
    autoescape=select_autoescape(["html", "xml"]),
)

app = FastAPI(title="Final Project: Multimodal Retrieval")
app.mount("/images", StaticFiles(directory=str(DATA / "images")), name="images")
app.mount("/charts", StaticFiles(directory=str(CHARTS)), name="charts")


def render(name, **context):
    return HTMLResponse(env.get_template(name).render(**context))


def top_results(scores):
    """按分数从高到低取前3条"""
    order = model.rank(scores)[:3]                      #Top-3下标
    return [
        {
            "row": f"{int(i) + 1:02d}",                 #行号(01~10)
            "score": float(scores[int(i)]),
            "img": records[int(i)]["img"],
            "text": records[int(i)]["text"],
        }
        for i in order
    ]


def save_chart(scores):
    """画分数柱状图"""
    name = f"{uuid.uuid4().hex}.png"
    labels = [f"{i:02d}" for i in range(1, len(scores) + 1)]
    make_score_chart(scores, labels, CHARTS / name)
    return f"/charts/{name}"


@app.get("/", response_class=HTMLResponse)
def home():
    return render("index.html")


@app.post("/search/text", response_class=HTMLResponse)
def search_text(query: str = Form(...)):
    if not query.strip():
        return render("index.html", error="请输入要搜索的文字。")
    q = model.encode_text(query)[0]                     #查询文字->512 维
    scores = img_features @ q                           #与每条img_feature点积
    results = top_results(scores)
    chart = save_chart(scores)
    return render("index.html", query=query, mode="text",
                  results=results, chart=chart)


@app.post("/search/image", response_class=HTMLResponse)
async def search_image(file: Optional[UploadFile] = File(None)):
    if file is None or not file.filename:
        return render("index.html", error="请先选择一张图片，再点击“图搜文”。")
    image_bytes = await file.read()                     #读进内存，后面显示和写文件都要用
    suffix = Path(file.filename).suffix.lower() or ".jpg"
    tmp = UPLOADS / f"{uuid.uuid4().hex}{suffix}"
    tmp.write_bytes(image_bytes)                        #把上传图片先存成文件

    try:
        q = model.encode_image(tmp)[0]                  #查询图片->512维
        scores = text_features @ q                      #与每条text_feature点积
    finally:
        tmp.unlink(missing_ok=True)                     #用完删除临时图片

    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".png": "image/png", ".webp": "image/webp",
            ".gif": "image/gif"}.get(suffix, "image/jpeg")
    query_image = f"data:{mime};base64,{base64.b64encode(image_bytes).decode('ascii')}"

    results = top_results(scores)
    chart = save_chart(scores)
    return render("index.html", mode="image",
                  results=results, chart=chart, query_image=query_image)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
