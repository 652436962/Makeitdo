# Python 系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“入门教材 → 语言进阶 → 工程化 → Web/数据/自动化 → 项目实战 → 源码阅读”组织一条可执行的 Python 学习路径。

> 星数为 2026-12-11 查询值，只作参考。Python 语法不难，真正拉开差距的是工程化、类型、测试、依赖管理、部署和读源码的能力。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础，偏好中文 | **jackfrued/Python-100-Days** |
| 零基础，能读英文 | **30-Days-Of-Python / practical-python** |
| 想系统补语言细节 | **Fluent Python 示例代码 + pytudes** |
| 想避开常见坑 | **wtfpython + wtfpython-cn** |
| 想练算法 | **TheAlgorithms/Python** |
| 想学工程化 | **uv + ruff + mypy + pytest + pre-commit** |
| 想写 Web API | **FastAPI** |
| 想做完整 Web 应用 | **Django** |
| 想写爬虫 | **Scrapy + httpx** |
| 想做数据应用 | **pandas/polars + Streamlit** |
| 想打包发布 | **uv/poetry + PyInstaller/Nuitka** |
| 想读源码 | **cpython / pytest / rich / httpx / SQLAlchemy** |

如果只选一条主线：

```text
Python 基础语法 / 数据结构
        ↓
标准库 + 类型提示 + 异常/文件/日志
        ↓
pytest + ruff + mypy + pre-commit
        ↓
uv/poetry + pyproject + 打包/CLI
        ↓
FastAPI 或 Django + SQL
        ↓
pandas/polars + 可视化
        ↓
读一个真实库的源码
```

> 新项目至少用 Python 3.12，优先 3.13/3.14；以依赖库支持为准。Python 2 已经 EOL，不要再学。

---

## 1. 入门教材与练习

| 仓库 | 星数 | 许可 | 特点 | 怎么用 |
|---|---:|---|---|---|
| [jackfrued/Python-100-Days](https://github.com/jackfrued/Python-100-Days) | 188k | 见仓库 | 中文 Python 100 天教程，覆盖基础、Web、数据分析、爬虫、机器学习 | 中文主线；内容多，按目录选学，不要从头到尾硬啃 |
| [Asabeneh/30-Days-Of-Python](https://github.com/Asabeneh/30-Days-Of-Python) | 80.5k | 见仓库 | 30 天 Python 挑战，英文，例子多、节奏清楚 | 英文入门主线；适合每天做练习 |
| [dabeaz-course/practical-python](https://github.com/dabeaz-course/practical-python) | 11.0k | CC-BY-SA-4.0 | David Beazley 的实用 Python 课程，强调真实数据处理和工程习惯 | 有基础后做第二遍；比“语法课”更接近实际工作 |
| [trekhleb/learn-python](https://github.com/trekhleb/learn-python) | 18.7k | MIT | 按主题拆分的 Python 脚本和速查表 | 当练习册和速查，不要当唯一教材 |
| [jerry-git/learn-python3](https://github.com/jerry-git/learn-python3) | 6.9k | MIT | Jupyter Notebook 形式的 Python 3 教学 | 喜欢 Notebook 边跑边学可以用；最后更新 2024 |
| [TheAlgorithms/Python](https://github.com/TheAlgorithms/Python) | 226.8k | MIT | 大量算法和数据结构实现 | 当题库和参考，不要当语言教材 |
| [realpython/python-guide](https://github.com/realpython/python-guide) | 30.0k | 见仓库 | Python 最佳实践指南，面向“会写一点之后怎么写得更好” | 学完基础后读，重点看项目结构、测试、文档、发布 |
| [vinta/awesome-python](https://github.com/vinta/awesome-python) | 339.3k | 见仓库 | Python 库、框架、工具大全 | 当字典查，不要从头读 |
| [521xueweihan/HelloGitHub](https://github.com/521xueweihan/HelloGitHub) | 194.4k | 见仓库 | 中文开源项目月刊，含大量 Python 入门项目 | 找练手项目和小工具时翻 |

### 阶段验收标准

学完这一层，应该能独立解释和使用：

- [ ] 基本类型、运算符、控制流、函数
- [ ] `list` / `dict` / `set` / `tuple` 的取舍
- [ ] 列表推导、生成器、迭代器
- [ ] 异常处理、文件读写、`pathlib`
- [ ] 模块、包、`import`、虚拟环境
- [ ] 类、继承、组合、`dataclass`
- [ ] 装饰器、上下文管理器、闭包
- [ ] 类型提示基础：`list[int]`、`Optional`、`Protocol`
- [ ] 标准库：`collections`、`itertools`、`functools`、`json`、`csv`、`logging`、`argparse`

---

## 2. 语言进阶与底层

| 仓库 | 星数 | 许可 | 看什么 | 什么时候看 |
|---|---:|---|---|---|
| [fluentpython/example-code-2e](https://github.com/fluentpython/example-code-2e) | 4.2k | MIT | 《Fluent Python》第 2 版示例：数据模型、序列、字典、函数、面向对象、并发 | 能写小项目后系统补语言细节 |
| [fluentpython/example-code](https://github.com/fluentpython/example-code) | 5.6k | MIT | 《Fluent Python》第 1 版示例 | 只看思路；API 以新版为准 |
| [norvig/pytudes](https://github.com/norvig/pytudes) | 24.5k | MIT | Peter Norvig 的短小但高难度 Python 程序 | 想练问题分解、算法和 Python 表达力时读 |
| [satwikkansal/wtfpython](https://github.com/satwikkansal/wtfpython) | 37.2k | WTFPL | Python 反直觉行为和坑 | 学完基础后读一遍，避免“看起来很对”的错 |
| [leisurelicht/wtfpython-cn](https://github.com/leisurelicht/wtfpython-cn) | 12.7k | WTFPL | wtfpython 中文翻译 | 中文辅助阅读；最后更新 2024 |
| [faif/python-patterns](https://github.com/faif/python-patterns) | 43.1k | 见仓库 | Python 设计模式和惯用法 | 写项目时查，不要一开始背模式 |
| [python/typeshed](https://github.com/python/typeshed) | 5.2k | 见仓库 | 标准库和第三方库的类型存根 | 学类型提示、写库、查类型签名时用 |
| [python/mypy](https://github.com/python/mypy) | 20.8k | 见仓库 | 静态类型检查器 | 项目变大后引入，不要一开始全量强制 |

### 推荐顺序

```text
基础语法 / 数据结构
        ↓
Fluent Python 示例（数据模型、函数、类、并发）
        ↓
wtfpython（避坑）
        ↓
pytudes（问题分解）
        ↓
读 CPython 的一个子系统
```

不要一上来读 `cpython` 的编译器/字节码全流程。先从 `list`、`dict`、对象模型、引用计数和 GC 开始。

---

## 3. 工程化：从“能跑”到“能维护”

| 仓库 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [astral-sh/uv](https://github.com/astral-sh/uv) | 93.2k | Apache-2.0 | 极快的 Python 包/项目管理器，可替代 pip + virtualenv + pip-tools 的很多工作 |
| [python-poetry/poetry](https://github.com/python-poetry/poetry) | 34.3k | MIT | 依赖管理和打包，`pyproject.toml` 工作流成熟 |
| [pdm-project/pdm](https://github.com/pdm-project/pdm) | 8.8k | MIT | 现代依赖管理，支持最新 PEP 标准 |
| [pypa/pip](https://github.com/pypa/pip) | 10.3k | MIT | Python 包安装器，必须会用 |
| [pypa/virtualenv](https://github.com/pypa/virtualenv) | 5.1k | MIT | 虚拟环境，理解隔离原理 |
| [pyenv/pyenv](https://github.com/pyenv/pyenv) | 45.2k | MIT | 管理多个 Python 版本 |
| [astral-sh/ruff](https://github.com/astral-sh/ruff) | 51.9k | MIT | 极快的 linter + formatter，Rust 实现；新项目首选 |
| [psf/black](https://github.com/psf/black) | 42.3k | MIT | 经典代码格式化工具；很多团队仍在用 |
| [python/mypy](https://github.com/python/mypy) | 20.8k | 见仓库 | 静态类型检查 |
| [pre-commit/pre-commit](https://github.com/pre-commit/pre-commit) | 15.7k | MIT | Git 提交前自动跑格式化、lint、类型检查 |
| [pytest-dev/pytest](https://github.com/pytest-dev/pytest) | 15.0k | MIT | Python 测试事实标准 |
| [HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis) | 9.5k | 见仓库 | 基于属性的测试，自动找边界条件 |
| [tox-dev/tox](https://github.com/tox-dev/tox) | 4.0k | MIT | 多 Python 版本/多环境测试矩阵 |
| [pyinstaller/pyinstaller](https://github.com/pyinstaller/pyinstaller) | 13.2k | 见仓库 | 打包成独立可执行文件；注意许可证例外条款 |
| [Nuitka/Nuitka](https://github.com/Nuitka/Nuitka) | 15.3k | AGPL-3.0 | 把 Python 编译成 C/可执行文件；许可证要注意 |
| [pydantic/pydantic](https://github.com/pydantic/pydantic) | 29.9k | MIT | 基于类型提示的数据校验，FastAPI 的核心依赖之一 |
| [fastapi/typer](https://github.com/fastapi/typer) | 20.6k | MIT | 用类型提示写 CLI，比 argparse 舒服 |
| [pallets/click](https://github.com/pallets/click) | 17.9k | BSD-3-Clause | 组合式 CLI 框架，生态成熟 |
| [Textualize/rich](https://github.com/Textualize/rich) | 58.1k | MIT | 终端富文本、表格、进度条、日志美化 |
| [Textualize/textual](https://github.com/Textualize/textual) | 38.0k | MIT | 用 Python 写终端 UI/TUI |
| [tqdm/tqdm](https://github.com/tqdm/tqdm) | 31.4k | 见仓库 | 进度条，脚本和数据处理常用 |
| [theskumar/python-dotenv](https://github.com/theskumar/python-dotenv) | 8.9k | BSD-3-Clause | 从 `.env` 读环境变量，12-factor 风格 |
| [ipython/ipython](https://github.com/ipython/ipython) | 16.8k | BSD-3-Clause | 交互式 Python，调试和探索数据常用 |
| [jupyterlab/jupyterlab](https://github.com/jupyterlab/jupyterlab) | 15.5k | BSD-3-Clause | Jupyter 计算环境 |
| [jupyter/notebook](https://github.com/jupyter/notebook) | 13.5k | BSD-3-Clause | 经典 Notebook |

### 推荐工程组合

```text
uv 或 poetry
    + ruff
    + mypy / pyright
    + pytest + pytest-cov + hypothesis
    + pre-commit
    + pyproject.toml
    + src/ 布局
```

### 推荐项目结构

```text
myapp/
├── pyproject.toml
├── README.md
├── .pre-commit-config.yaml
├── src/
│   └── myapp/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       └── core.py
├── tests/
│   ├── test_core.py
│   └── test_cli.py
└── docs/
```

### 必学工程技能

- [ ] 用 `uv` 或 `poetry` 创建项目、加依赖、锁版本
- [ ] `pyproject.toml` 写项目元数据、依赖、脚本入口
- [ ] 虚拟环境隔离，不往系统 Python 里乱装包
- [ ] `ruff check` / `ruff format`
- [ ] `mypy` 或 `pyright` 类型检查
- [ ] `pytest` 写单元测试、参数化测试、fixture
- [ ] `pytest-cov` 看覆盖率
- [ ] `pre-commit` 挂格式化、lint、类型检查
- [ ] GitHub Actions 跑测试矩阵
- [ ] `python -m build` / `twine` 发布包
- [ ] `PyInstaller` / `Nuitka` 打包可执行文件

---

## 4. Web、API 与自动化

| 项目 | 星数 | 许可 | 定位 | 适合谁 |
|---|---:|---|---|---|
| [fastapi/fastapi](https://github.com/fastapi/fastapi) | 105.3k | MIT | 现代异步 API 框架，类型提示、自动 OpenAPI 文档 | 新 API 项目首选 |
| [django/django](https://github.com/django/django) | 91.3k | BSD-3-Clause | 全栈 Web 框架，ORM、Admin、Auth、模板齐全 | 想做完整网站/后台 |
| [pallets/flask](https://github.com/pallets/flask) | 74.7k | BSD-3-Clause | 轻量 Web 框架，灵活、生态成熟 | 小服务、教学、已有项目 |
| [scrapy/scrapy](https://github.com/scrapy/scrapy) | 65.9k | BSD-3-Clause | 爬虫框架，选择器、管道、限速、扩展 | 系统学爬虫 |
| [psf/requests](https://github.com/psf/requests) | 54.9k | Apache-2.0 | 经典同步 HTTP 客户端 | 基础 HTTP 请求 |
| [encode/httpx](https://github.com/encode/httpx) | 16.1k | BSD-3-Clause | 现代 HTTP 客户端，支持同步/异步 | FastAPI/async 项目 |
| [celery/celery](https://github.com/celery/celery) | 29.3k | 见仓库 | 分布式任务队列 | 后台任务、定时任务 |
| [sqlalchemy/sqlalchemy](https://github.com/sqlalchemy/sqlalchemy) | 12.3k | MIT | Python SQL 工具包和 ORM | 不绑 Django 时首选 |
| [Kludex/uvicorn](https://github.com/Kludex/uvicorn) | 11.3k | BSD-3-Clause | ASGI 服务器 | 跑 FastAPI/Starlette |
| [streamlit/streamlit](https://github.com/streamlit/streamlit) | 46.7k | Apache-2.0 | 快速做数据应用/仪表盘 | 数据 demo、内部工具 |
| [gradio-app/gradio](https://github.com/gradio-app/gradio) | 44.3k | Apache-2.0 | 快速做 ML/数据界面 | 模型演示、交互原型 |
| [plotly/dash](https://github.com/plotly/dash) | 24.5k | MIT | 数据分析 Web 应用 | 需要更可控的仪表盘 |
| [bokeh/bokeh](https://github.com/bokeh/bokeh) | 20.5k | BSD-3-Clause | 浏览器交互可视化 | 大数据量交互图 |

### 怎么选

- **新 API**：FastAPI + Pydantic + SQLAlchemy + pytest。
- **完整网站/后台**：Django，自带 Admin 和 Auth，少造轮子。
- **小服务/教学**：Flask，先理解请求-响应和路由。
- **爬虫**：Scrapy 做工程化爬虫；小任务用 httpx + selectolax/BeautifulSoup。
- **数据 Demo**：Streamlit 最快；需要复杂交互再上 Dash。

### Web 学习顺序

```text
HTTP / REST / JSON
        ↓
Flask 或 FastAPI 小服务
        ↓
Pydantic 校验 + 错误处理
        ↓
SQLAlchemy / Django ORM
        ↓
认证、权限、迁移、日志
        ↓
pytest + httpx 测试
        ↓
部署：uvicorn/gunicorn + 反向代理
```

不要把 Flask 开发服务器直接放到生产环境。生产用 `uvicorn`/`gunicorn`，前面加 Nginx/Caddy，配置环境变量和日志。

---

## 5. 数据、科学与自动化

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [numpy/numpy](https://github.com/numpy/numpy) | 33.7k | 见仓库 | 多维数组和数值计算基础 |
| [pandas-dev/pandas](https://github.com/pandas-dev/pandas) | 50.8k | BSD-3-Clause | 表格数据处理，数据分析事实标准 |
| [pola-rs/polars](https://github.com/pola-rs/polars) | 40.8k | MIT | Rust 实现的高性能 DataFrame，适合大数据/懒执行 |
| [duckdb/duckdb](https://github.com/duckdb/duckdb) | 44.0k | MIT | 嵌入式分析数据库，直接 SQL 查 CSV/Parquet |
| [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib) | 23.6k | 见仓库 | 基础绘图，控制力强 |
| [mwaskom/seaborn](https://github.com/mwaskom/seaborn) | 14.1k | BSD-3-Clause | 统计可视化，基于 matplotlib |
| [plotly/plotly.py](https://github.com/plotly/plotly.py) | 19.0k | MIT | 交互式图表 |
| [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn) | 68.6k | BSD-3-Clause | 经典机器学习 |
| [scipy/scipy](https://github.com/scipy/scipy) | 15.3k | BSD-3-Clause | 科学计算、优化、信号处理 |
| [statsmodels/statsmodels](https://github.com/statsmodels/statsmodels) | 11.8k | BSD-3-Clause | 统计建模、计量经济学 |
| [pytorch/pytorch](https://github.com/pytorch/pytorch) | 106.0k | 见仓库 | 深度学习 |
| [huggingface/transformers](https://github.com/huggingface/transformers) | 169.8k | Apache-2.0 | 预训练模型推理/训练 |
| [dask/dask](https://github.com/dask/dask) | 14.0k | BSD-3-Clause | 并行计算，扩展 pandas/numpy |
| [apache/airflow](https://github.com/apache/airflow) | 47.9k | Apache-2.0 | 工作流调度 |
| [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) | 24.3k | Apache-2.0 | 现代数据工作流编排 |
| [dagster-io/dagster](https://github.com/dagster-io/dagster) | 16.5k | Apache-2.0 | 数据资产编排 |

### 数据方向建议

- 先学 `pandas`，再学 `polars`；不要一开始纠结“谁替代谁”。
- 数据量不大时 pandas 足够；CSV/Parquet 分析可以用 DuckDB。
- 画图先 matplotlib/seaborn，交互图用 plotly。
- 不要用 `iterrows()` 处理大表；优先向量化、`groupby`、`merge`。
- 机器学习先 scikit-learn 打基础，再 PyTorch。
- 数据管道先脚本 + 定时任务，复杂了再上 Airflow/Prefect/Dagster。

### 自动化方向

Python 很适合写自动化：

- 文件整理：`pathlib`、`shutil`、`watchdog`
- 命令行：`typer` / `click` / `argparse`
- 日志：`logging`
- 定时：`schedule` / `APScheduler` / 系统 cron
- 浏览器：`playwright` / `selenium`
- 办公文件：`openpyxl` / `python-docx` / `pypdf`
- 系统监控：`psutil`

不要把所有自动化都写成“一个巨大的脚本”。拆成函数、模块、配置和测试，后面才好维护。

---

## 6. 项目实战：按难度递进

| 项目 | 难度 | 练什么 |
|---|---|---|
| 文件整理器 / 日志分析器 | 入门 | `pathlib`、`argparse`/`typer`、异常、测试 |
| 命令行 Todo / 记账工具 | 入门到中 | CLI、JSON/SQLite、打包、单元测试 |
| FastAPI 任务 API | 中 | Pydantic、SQLAlchemy、httpx、pytest、OpenAPI |
| Django 博客 / 小型商城 | 中高 | ORM、Auth、Admin、迁移、模板、部署 |
| Scrapy 爬虫 + 数据管道 | 中 | 选择器、分页、限速、去重、存储 |
| Streamlit 数据仪表盘 | 中 | pandas/polars、plotly、缓存、部署 |
| 自己的 PyPI 包 | 中 | `pyproject.toml`、版本、文档、CI、发布 |
| 读一个真实库的子系统 | 高 | 源码结构、测试、设计取舍 |

### 推荐实战顺序

1. **CLI 工具**：`typer` + `rich` + `pytest`，做一个日志分析器或文件整理器。
2. **Web API**：FastAPI + SQLAlchemy + Pydantic，做任务/笔记 API。
3. **完整 Web**：Django 做博客或小型商城，练 ORM、Auth、Admin、迁移。
4. **爬虫**：Scrapy 抓一个公开站点，做去重、限速、存储和重试。
5. **数据应用**：pandas/polars + Streamlit，做一个可交互报表。
6. **发布**：把自己的工具打成包，发到 PyPI，补 README、CI、版本号。

每个项目都要有：

- `README.md`：安装、运行、示例
- `pyproject.toml`
- 测试和 CI
- 至少一个真实使用场景
- 错误处理和日志
- 许可证说明

---

## 7. 源码阅读：进阶阶段

| 仓库 | 星数 | 看什么 | 建议 |
|---|---:|---|---|
| [python/cpython](https://github.com/python/cpython) | 78.0k | 对象模型、`list`/`dict`、引用计数、GC、字节码、import | 先从 `Objects/` 和 `Python/` 的对象/容器看起，不要从编译器全流程硬啃 |
| [pytest-dev/pytest](https://github.com/pytest-dev/pytest) | 15.0k | 测试收集、fixture、插件、断言重写 | 想写 pytest 插件时读 |
| [Textualize/rich](https://github.com/Textualize/rich) | 58.1k | 终端渲染、样式、表格、进度条 | 想看“Python 怎么把终端玩出花”时读 |
| [encode/httpx](https://github.com/encode/httpx) | 16.1k | HTTP 客户端、传输层、同步/异步 | 想理解 requests/httpx 差异时读 |
| [sqlalchemy/sqlalchemy](https://github.com/sqlalchemy/sqlalchemy) | 12.3k | Engine、连接池、SQL 表达式、ORM | 想深入数据库层时读 |
| [pola-rs/polars](https://github.com/pola-rs/polars) | 40.8k | Rust/Python 边界、懒执行、查询优化 | 想看 Python 调 Rust 高性能库时读 |
| [fastapi/fastapi](https://github.com/fastapi/fastapi) | 105.3k | 类型提示、依赖注入、OpenAPI | 想理解“类型驱动框架”时读 |
| [pydantic/pydantic](https://github.com/pydantic/pydantic) | 29.9k | 类型校验、模型、pydantic-core | 想写校验/配置库时读 |
| [python-poetry/poetry](https://github.com/python-poetry/poetry) | 34.3k | 依赖解析、锁定、打包 | 想理解包管理时读 |
| [astral-sh/uv](https://github.com/astral-sh/uv) | 93.2k | Rust 实现的包管理、解析、缓存 | 想看现代 Python 工具链架构时读 |

读源码不要从头读到尾。选一个功能，例如：

- `cpython` 的 `list` 如何扩容
- `pytest` 如何发现测试和注入 fixture
- `rich` 如何渲染表格
- `httpx` 如何组织 transport
- `sqlalchemy` 如何管理连接池
- `polars` 如何从 Python 调 Rust

读完写笔记，最好再提一个 issue 或 PR。

---

## 8. 一条 12 周路线

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1–2 周 | 基础语法、数据结构、函数、类、异常、文件 | 每天写小程序，覆盖 `list/dict/str` |
| 第 3 周 | 标准库：`pathlib`、`collections`、`itertools`、`json`、`logging` | 一个多文件 CLI 小工具 |
| 第 4 周 | 类型提示、`dataclass`、生成器、装饰器、上下文管理器 | 重构旧代码，加类型和测试 |
| 第 5 周 | `uv`/`poetry`、`pyproject.toml`、`ruff`、`mypy`、`pre-commit` | 规范的项目骨架 |
| 第 6 周 | `pytest`、fixture、参数化、覆盖率、CI | 带测试和 GitHub Actions 的项目 |
| 第 7 周 | FastAPI + Pydantic + SQLAlchemy | 一个可用的 REST API |
| 第 8 周 | 认证、错误处理、日志、迁移、部署 | 能部署的 API |
| 第 9 周 | `httpx`/async、并发、后台任务 | 异步客户端或任务队列 demo |
| 第 10 周 | pandas/polars + 可视化 | 一个数据分析报告/仪表盘 |
| 第 11 周 | 打包/发布/容器化 | PyPI 包或 Docker 镜像 |
| 第 12 周 | 读 `pytest`/`rich`/`httpx` 的一个子系统 | 源码笔记 + 改进点 |

---

## 9. 学习原则与避坑

- **不要学 Python 2。** 新项目用 Python 3.12+，按依赖支持选择 3.13/3.14。
- **不要往系统 Python 里全局装包。** 每个项目一个虚拟环境；`uv`/`poetry`/`venv` 都行。
- **不要只写 `requirements.txt`。** 新项目优先 `pyproject.toml`，锁文件固定依赖。
- **不要用裸 `except:`。** 捕获具体异常，保留 traceback，别把错误吞掉。
- **小心可变默认参数。** `def f(x=[])` 是经典坑。
- **`is` 比较身份，`==` 比较值。** 不要用 `is` 比较字符串/数字。
- **小心闭包的延迟绑定。** 循环里创建 lambda 时尤其明显。
- **不要对不可信输入用 `eval`/`exec`。** 这是安全漏洞，不是“灵活”。
- **GIL 还在。** I/O 密集用线程/async，CPU 密集用多进程、原生扩展或 Rust 库；free-threaded 构建另说。
- **async 里不要调用阻塞函数。** 会卡住事件循环；用 `asyncio.to_thread` 或异步库。
- **Flask 开发服务器不要上生产。** 用 `uvicorn`/`gunicorn` + 反向代理。
- **数据库不要拼 SQL 字符串。** 用参数化查询/ORM，防 SQL 注入。
- **不要把密钥写进代码。** 用环境变量/密钥管理，`.env` 不要提交。
- **性能先 profile。** 用 `cProfile`、`py-spy`、`scalene` 找瓶颈，不要凭感觉微优化。
- **大表不要 `iterrows()`。** 优先向量化、`groupby`、`merge`，或换 polars/duckdb。
- **测试不要只 mock。** 关键路径要有集成测试；mock 太多会测到“假系统”。
- **注意许可证。** `Nuitka` 是 AGPL-3.0；部分项目未标许可证，商用/ redistribution 前确认。
- **旧教程注意版本。** Django/Flask/FastAPI、pandas、PyTorch API 都变过；以当前官方文档为准。
- **AI 生成的代码要测试和审查。** 尤其是依赖、异常处理、安全和边界条件。

---

## 10. 最后验收

学完这条路线，目标不是“看过多少 Python 教程”，而是拥有一个自己的 Python 项目：

- [ ] 能用 `uv` 或 `poetry` 从零创建项目
- [ ] 有清晰的 `src/` 结构、`pyproject.toml`、README
- [ ] 有类型提示，能跑 `ruff` 和 `mypy`/`pyright`
- [ ] 有 `pytest` 测试和 CI
- [ ] 能写 CLI 工具并打包
- [ ] 能写一个可部署的 Web API 或 Django 应用
- [ ] 能用 pandas/polars 做一次真实数据分析
- [ ] 能解释 GIL、生成器、装饰器、上下文管理器、async 的基本取舍
- [ ] 能读一个真实库的子系统，并写笔记
- [ ] 能说清楚自己的项目哪里不行，下一步怎么改

这比收藏一堆 Python 教程更接近真正的系统学习。
