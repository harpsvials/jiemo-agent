# 芥末 · 本地智能体助手

一个单文件 HTML 智能体，界面参考芥菜种教会「芥末」智能体（zhuzhouchurch.com/ai.html），由你自己设备上的 [Ollama](https://ollama.com) 模型驱动。问答记录只保存在本机浏览器，不上传、不同步。

![主题](https://img.shields.io/badge/主题-白天%2F夜间-8FBF5F) ![依赖](https://img.shields.io/badge/依赖-Ollama-E0AE33) ![单文件](https://img.shields.io/badge/形态-单文件%20HTML-16281C)

## 功能

- **聊天**：流式回答，思考过程折叠显示（可随时拖动滚动条），点气泡复制，回答中可停止
- **连接**：默认本机 Ollama（`http://localhost:11434`），设置页可填局域网 / Tailscale 远程 IP，一键测试连接、切换模型
- **记录**：问答按日期归档，单条删除、清空、底部弹层查看详情，顶栏角标计数
- **外观**：深绿夜间 / 暖纸白天双主题，手机式圆角外壳，移动端适配
- **设置**：模型选择、深度思考开关、系统提示词（人设）、主题，全部本地保存

## 快速开始

1. 安装 [Ollama](https://ollama.com) 并拉取模型，例如：

   ```bash
   ollama pull qwen3:4b
   ```

2. 允许本地网页跨域访问（直接双击打开 HTML 时需要），然后重启 Ollama：

   ```bash
   # macOS
   launchctl setenv OLLAMA_ORIGINS "*"
   # 完全退出 Ollama 应用后重新打开
   ```

3. 双击打开 `index.html`，即可对话。

## 远程调用（局域网 / 外网）

主机上让 Ollama 监听所有网卡：

```bash
# macOS
launchctl setenv OLLAMA_HOST "0.0.0.0"
# 完全退出 Ollama 后重新打开；防火墙放行 11434 端口
```

客户端在设置页填 `http://主机IP:11434`。外网推荐用 [Tailscale](https://tailscale.com) 组虚拟局域网后填其 100.x IP。

> ⚠️ Ollama 本身没有鉴权，请勿将 11434 端口直接暴露到公网。

## 目录结构

```
index.html                          智能体页面（单文件，自包含头像）
data/CKJV中文英王钦定本_全文.txt      中文英王钦定本圣经全文（66卷1189章31102节，纯中文，带节引用）
data/ckjv原始数据.js                 CKJV 原始数据（含与和合本差异处的英文对照标注）
data/旧约圣经背景注释_全文.txt        《旧约圣经背景注释》提取文本（1170页，带页码溯源标记）
data/新约圣经背景注释_全文.txt        《新约圣经背景注释》提取文本（405页，双栏按阅读顺序重排）
data/使徒教父著作_全文.txt            《使徒教父著作》提取文本（369页）
data/基督徒文摘解经系列_全文.txt      《基督徒文摘解经系列》（黄迦勒）全文，按【卷大纲/章节/节】标记切块
data/大卫鲍森新旧约纵览全集_全文.txt  《大卫鲍森新旧约纵览全集》EPUB 提取文本（99讲，按讲次标记）
scripts/parse_ckjv.py               从原始数据生成纯中文全文的脚本
scripts/extract_commentary.py       PDF 书籍按阅读顺序提取文本的工具（单栏/双栏自适应）
scripts/extract_epub.py             EPUB 按 spine 顺序提取纯文本的工具
```

## 数据说明

- CKJV（Chinese King James Version，中文英王钦定本）经文数据来自 [ckjv.asia](https://www.ckjv.asia/ckjv_god_sc/database.html)，已按其页面显示逻辑去除英文对照括注，按书卷章节整理。
- 《旧约圣经背景注释》《新约圣经背景注释》《使徒教父著作》的提取文本来自仓库所有者合法持有的电子书，仅供个人学习研究；版权归原作者与出版方所有，请勿用于商业传播。如权利方提出异议，将立即移除相关文件。
- 《基督徒文摘解经系列》（黄迦勒）与《大卫鲍森新旧约纵览全集》由仓库所有者提供并授权存入，仅供个人学习研究；版权归原作者与出版方所有，请勿用于商业传播。如权利方提出异议，将立即移除相关文件。

## 技术说明

- 原生 HTML/CSS/JS，无任何框架与构建工具，单文件离线可用
- 通过 Ollama `/api/chat` 流式接口生成回答；qwen3 系列用 `/no_think` 软开关分离思考与正文
- 历史与设置存于 `localStorage`

## 许可

代码部分可自由使用与修改；经文数据版权归原发布方所有，请遵循其使用条款。