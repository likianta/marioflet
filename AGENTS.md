# AGENTS.md

## 代码提交规则

- 如果涉及到文件改动, 并且产生 git 差异, 则在回复的末尾给我提供一个 commit 信息参考 (不要自己提交, 我会复制这个信息然后手动提交).
- 格式要求: 英文, 全小写, 没有 `prefix-tag`, 建议在 50 字符以内, 如果改动过多导致信息过多, 可以省略不重要的内容. 参考我最近几次历史提交信息文本风格.
- 如果只修改了 .gitignore 范围内的文件, 没有产生 git 差异, 则不需要提供 commit 信息参考.
- 如果更改了其他项目的代码 (受版本控制的项目), 也为它们提供对应的提交信息参考. 注意信息格式要求可能存在差异: 有些第三方项目要求带 `prefix-tag`, 有些要求首字母大写. 请根据它的最近几次的提交历史来确认对应的风格.

## 将 marioflet 安装到其他项目

1. 更新本项目的 `pyproject.toml:project:version:alpha_number`, 例如 "0.1.0a6" -> "0.1.0a7"
2. `uv build --wheel`, 生成 `dist/marioflet-<version>-py3-none-any.whl`
3. `cp dist/marioflet-<version>-py3-none-any.whl C:\Likianta\workspace\dev.master.likianta\likianta-domain\data\dev_dist\marioflet`. 由于 `likianta-domain\data\dev_dist` 暴露到了 localhost:2131, 所以其他项目如果配置了私有源 :2131, 就能安装 marioflet.
4. 在第三方项目的 pyproject.toml 中, 添加以下内容:

    ```toml
    [project]
    ...
    dependencies = [
        ...,
        "marioflet>=<version>",
        ...
    ]

    ...

    [[tool.uv.index]]
    name = "likianta"
    url = "http://localhost:2131/"
    explicit = true

    [tool.uv.sources]
    marioflet = { index = "likianta" }
    ```

5. 在第三方项目中运行 `uv sync`
