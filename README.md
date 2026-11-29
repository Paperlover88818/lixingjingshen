# 解析几何复习网站流水线

本项目将扫描型教材先 OCR，再按第二、三章调用 DeepSeek 整理，最后由静态网页展示。

## 一键流程

需要在 macOS 终端中执行（API Key 只存在于该终端环境，不会写入网页）：

```bash
cd "/Users/paperlover/Documents/ChatGPT/带我学解几"
export DEEPSEEK_API_KEY='你的新Key'
swift scripts/ocr_pdf.swift \
  "/Users/paperlover/Downloads/101教材 几何学 杨翎 彩色600dpi(不要外传)(1).pdf" \
  work/ocr.jsonl
/Users/paperlover/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
  scripts/deepseek_pipeline.py work/ocr.jsonl data
```

然后启动网页：

```bash
python3 -m http.server 8000 --directory .
```

浏览器打开 <http://localhost:8000/web/>。

也可以直接执行 `./serve.sh`，它会启动本地服务器并尝试打开浏览器。

如果希望关闭终端后继续执行，可在设置 API Key 的同一个终端运行：

```bash
./run_unattended.sh
tail -f work/pipeline.log
```

随时查看摘要进度：

```bash
./status.sh
```

`tail -f work/pipeline.log` 只是在看日志，按 `Ctrl+C` 只会退出查看，不会停止后台任务。

该后台任务会自动重试临时网络/API 错误，按已生成的文件断点续跑，不会重复处理已完成的小节。完成后会自动退出；网页仍可用 `./serve.sh` 打开。

OCR 和 DeepSeek 内容均是可重复运行的中间产物；API Key 不要写入文件、不要提交 Git、不要放进 `web/`。
