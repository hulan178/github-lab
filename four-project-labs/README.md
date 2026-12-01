# 四个可复现的开源练习

| 项目 | 这一版加了什么 | 验证 |
| --- | --- | --- |
| [Ollama](https://github.com/ollama/ollama) | 根据短笔记批量出题，预设答案绑定原文，可导出 Anki TSV。 | 本机 Qwen2.5 0.5B 输出的两张卡通过校验。 |
| [Dify](https://github.com/langgenius/dify) | 证据门控节点，筛掉空片段、未知编号和低分片段。 | 14 道离线检索题及门控单测。Dify 实例待联调。 |
| [llm.c](https://github.com/karpathy/llm.c) | 为 3,568 参数的 CPU 小实验加上留出样本评估。 | Windows 上编译，实际测量 40 次更新。 |
| [Koodo Reader](https://github.com/koodo-reader/koodo-reader) | 法语悬疑短篇加章末回忆、独立答案页、间隔复习和八张词卡。 | 新版 EPUB 已导入，练习及答案链接已核对。 |

## Ollama 从原文做复习卡

需要 Python 3.10+、运行中的本机 Ollama 和已下载的 `qwen2.5:0.5b`。

```powershell
python ollama/quiz.py
python ollama/quiz.py --cards ollama/sample-cards.json --format anki --output fft-cards.tsv
```

把自己的材料填入 `note`，考点填入 `request`，可信答案填入 `expected`。例如资料写「频率格间距 4 Hz」，预设答案就填 `4 Hz`。脚本会检查数字边界，`14 Hz` 和 `0.4 Hz` 都无法作为 `4 Hz` 的原文依据。批量导出前，两栏都要通过格式检查，答案需要对上预设值，题干也不能包含该值。读一眼题干是否问到了预期概念，再导入 Anki。`ollama/sample-review.tsv` 是本次实测生成的两张卡。

## Dify 课程答疑的证据门控

```powershell
python dify/evidence_check.py
python dify/evidence_check.py '302 Hz 为什么会有频谱泄漏？'
```

这是独立的关键词与拒答练习。比如「游戏内存泄漏」和「SQLite DB 文件」应返回资料未覆盖。实际在 Dify 里搭建下面的流程。

1. 将 `dify/knowledge/` 的五份自编材料导入同一知识库，保留 S1–S5 的文件名前缀。
2. 将知识检索的 `result` 接到 Python 代码节点的 `chunks` 输入，粘贴 `dify/evidence_gate.py`。`minimum_score` 缺省为 0。若你的分数已归一化，可配置严格阈值并用预览查看实际保留的内容。
3. 配置代码节点输出 `has_evidence`（数字）、`source_ids`（字符串数组）和 `context`（字符串）。`has_evidence = 0` 时直接回答「目前资料没有覆盖这个问题。」`has_evidence = 1` 时调用 LLM，并将 `prompt.txt` 中的占位文字换成代码节点的 `context` 变量。
4. 用 `qa_cases.json` 核对答复中的 [S1] 等文本编号确实支持结论。当前验证覆盖 Python 代码与样例数据，Dify Chatflow 路径需要在实例中检查。

## llm.c 训练损失和留出评估一起看

在 Visual Studio 2022 的 x64 Native Tools Command Prompt 中进入 `llmc/`，运行 `build-mini.cmd 40`。传 `1` 可以单独观察第一次更新。完整实测记录在 `llmc/loss.csv`。

| 更新次数 | 训练损失 | 留出损失 | 留出 token 准确率 |
| ---: | ---: | ---: | ---: |
| 0 | 2.133744 | 2.052791 | 6.25% |
| 10 | 0.694612 | 0.892390 | 93.75% |
| 20 | 0.129981 | 0.248801 | 100% |
| 40 | 0.008691 | 0.090457 | 93.75% |

训练序列分别从 0 和 3 开始，留出序列从 1 和 5 开始，四条序列都遵循相同的循环规则。留出准确率只按 16 个 token 计分，错 1 个就下降 6.25 个百分点。先做留出前向，再做训练前向和反向，让梯度始终来自训练批次。

上游子集固定在 [f1e2ace](https://github.com/karpathy/llm.c/tree/f1e2ace651495b74ae22d45d1723443fd00ecd3a)，附其 MIT License。上游矩阵乘法中的一个展开因子使用枚举常量，以兼容 MSVC 的数组声明。

## Koodo Reader 一篇法语短篇读三遍

导入 [Le-message-de-22h17.epub](reading/Le-message-de-22h17.epub)。先顺读两章并回答章末问题，再读 `Carnet de lecture`，最后打开独立的 `Réponses` 页核对。隔两天复述故事，一周后解释收到消息与录制消息的时间差异。写作挑战要求用 `d’après` 和 `pourtant` 写 75–100 词。

`reading/vocabulary.tsv` 是可导入 Anki 的法中词卡。修改故事后，运行 `python reading/build_epub.py` 重建 EPUB。

## 本地复验

```powershell
python reading/build_epub.py
python -m unittest discover -s tests
python dify/evidence_check.py
```

复验命令只使用 Python 标准库。Ollama 实际出题、Dify 实例和 C 编译分别有各自的运行前提。
