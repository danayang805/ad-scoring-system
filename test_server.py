from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn
import os

app = FastAPI(title="AI视频制作工具测试")

# 创建必要的目录
os.makedirs("static", exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页面"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="""
        <html>
            <head><title>AI视频制作工具</title></head>
            <body>
                <h1>AI视频制作工具</h1>
                <p>服务正在运行！</p>
                <p>请稍后，我们正在完善功能...</p>
            </body>
        </html>
        """)

@app.get("/test")
async def test():
    return {"message": "服务运行正常！"}

if __name__ == "__main__":
    print("启动AI视频制作工具服务...")
    uvicorn.run(app, host="0.0.0.0", port=8000)