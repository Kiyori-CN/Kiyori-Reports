"""Versioned review data. Input is text, never executable Markdown or instructions."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
import hashlib
import json
import re
import unicodedata
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from archive_store import relative, require

MAX_BYTES = 2_000_000
ZONE = timezone(timedelta(hours=8))
REVISION = "kiyori.review/1"
PROFILES = {
    "comprehensive": ("综合审查", "审查报告", "01"),
    "code-review": ("专项源码审查", "审查报告", "04"),
    "investigation": ("缺陷调查", "审查报告", "07"),
    "ui-ux": ("界面和交互评审", "审查报告", "03"),
    "performance": ("性能与包体分析", "审查报告", "05"),
    "architecture": ("架构评审", "审查报告", "04"),
    "black-box": ("黑盒测试", "验收记录", "08"),
    "research": ("技术调研", "技术调研", "09"),
    "verification": ("独立复核", "审查报告", "08"),
    "acceptance": ("验收记录", "验收记录", "08"),
}
BATCH_PATTERN = r"[0-9]{8}-[a-z][a-z0-9-]{1,39}"
ID_PATTERN = r"[A-Za-z][A-Za-z0-9_-]{0,48}"
UID_PATTERN = BATCH_PATTERN + "/" + ID_PATTERN
Key = Annotated[str, Field(pattern="^" + BATCH_PATTERN + "$")]
IssueID = Annotated[str, Field(pattern="^" + ID_PATTERN + "$")]
UID = Annotated[str, Field(pattern="^" + UID_PATTERN + "$")]
Label = Annotated[str, Field(min_length=1, max_length=180, pattern=r"^[^\r\n\t]+$")]
Text = Annotated[str, Field(min_length=1, max_length=8000)]
Hash = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ObjectID = Annotated[str, Field(pattern=r"^[0-9a-f]{40}([0-9a-f]{24})?$")]
Items = Annotated[list[Text], Field(max_length=48)]
List1 = Annotated[list[Text], Field(min_length=1, max_length=48)]
Grade = Literal["critical", "major", "moderate", "minor", "informational", "unknown"]
Estimate = Literal["low", "medium", "high", "unknown"]
Method = Literal[
    "source", "unit", "integration", "build", "device", "benchmark", "user", "document", "inference", "design"
]
CONFIDENCE = {
    "confirmed": "已确认依据",
    "conditional": "条件成立",
    "hypothesis": "待验证假设",
    "proposal": "设计建议",
}
EVIDENCE = {
    "source": "源码",
    "unit": "单元测试",
    "integration": "集成测试",
    "build": "构建",
    "device": "设备观察",
    "benchmark": "测量",
    "user": "用户反馈",
    "document": "文档",
    "inference": "推断",
    "design": "设计评审",
}
KINDS = {
    "bug": "缺陷",
    "risk": "风险",
    "ux": "体验",
    "improvement": "优化",
    "research": "研究结论",
    "test": "测试记录",
}
LINKS = {
    "duplicate": "重复",
    "root_cause": "共同根因",
    "depends_on": "依赖",
    "causes": "引发",
    "reviews": "复核",
    "supersedes": "替代",
    "regression": "回归",
    "conflicts": "结论冲突",
    "related": "相关",
}
SECRET = re.compile(
    r"(?i)(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:gh[pousr]_|github_pat_|sk-(?:proj-)?|AIza)[a-z0-9_-]{20,}"
    r"|(?:authorization\s*[:=]\s*(?:bearer|basic)\s+|(?:api[_-]?key|access[_-]?token|password|passwd|sessionid|sessdata|cookie)\s*[:=]\s*[\"']?)[^\s\"']{10,}"
    r"|(?:https?://[^\s/]+:[^\s/]+@|[?&](?:token|sig|access_token|key|api_key|signature)=[^ \n&]{8,}))"
)
UNSAFE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u0085\u2028-\u202e\u2066-\u2069\ud800-\udfff]")
ACTIVE = re.compile(
    r"(?i)<\s*(?:script|iframe|object|embed|svg|style|form)\b|(?:javascript|vbscript|data):\s*(?:text/|application/|image/|alert|eval)"
)
SOURCE_EXT = {
    ".kt",
    ".kts",
    ".java",
    ".rs",
    ".cpp",
    ".cc",
    ".c",
    ".h",
    ".hpp",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".py",
    ".xml",
    ".gradle",
    ".toml",
    ".json",
    ".md",
    ".txt",
    ".html",
    ".css",
    ".aidl",
    ".proto",
    ".sql",
    ".pro",
    ".cmake",
    ".sh",
    ".yml",
    ".yaml",
    ".properties",
}
SENSITIVE_PATH = re.compile(
    r"(?i)(?:^|/)(?:local\.properties|gradle\.properties|credentials?[^/]*|secrets?[^/]*|keystore[^/]*|service.account[^/]*|google-services\.json|id_rsa|work|build|node_modules)(?:/|$)"
)


def check_text(value, path="输入", depth=0):
    require(depth <= 30, "输入嵌套超限")
    if isinstance(value, str):
        require(not UNSAFE.search(value), f"{path} 含控制字符或非法编码")
        require(not SECRET.search(value), f"{path} 疑似含凭据，请先脱敏")
        require(not ACTIVE.search(value), f"{path} 含活动内容，请改用纯文本")
        require(
            not re.search(
                r"(?i)(?:file://|(?<![a-z0-9])[A-Z]:[\\/](?![\\/])|\\\\[^\\/\s]+[\\/]|(?<![a-z0-9_./-])/(?:users|home)/[^\s/]+/)",
                value,
            ),
            f"{path} 请使用项目相对路径并移除本机私人路径",
        )
    elif isinstance(value, dict):
        for key, v in value.items():
            check_text(key, "字段名", depth + 1)
            check_text(
                v, path + "." + (key if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,35}", key) else "?"), depth + 1
            )
    elif isinstance(value, list):
        for i, v in enumerate(value):
            check_text(v, f"{path}[{i}]", depth + 1)


def decode(raw):
    def unique(pairs):
        d = {}
        for k, v in pairs:
            require(k not in d, "JSON 字段重复")
            d[k] = v
        return d

    def reject(_):
        raise ValueError("JSON 不能包含非有限数字")

    require(len(raw) <= MAX_BYTES, "输入超过 2 MB，请拆分批次")
    try:
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8-sig")
        return json.loads(raw, object_pairs_hook=unique, parse_constant=reject)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("需要 UTF-8 JSON 对象，检查语法、编码和嵌套深度") from exc


def canonical(value):
    return (
        json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True) + "\n"
    ).encode("utf-8")


def token(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def parse_date(value):
    require(
        re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)", value
        ),
        "需要含秒及时区的 ISO 8601 时间",
    )
    dt = datetime.fromisoformat(value)
    require(dt.utcoffset() is not None, "时间缺少时区")
    return dt


def source_path(path):
    from pathlib import PurePosixPath

    relative(path)
    require(
        unicodedata.normalize("NFC", path) == path and not SENSITIVE_PATH.search(path),
        "拒绝私有、临时或不规范的定位路径",
    )
    require(
        PurePosixPath(path).suffix.lower() in SOURCE_EXT
        or PurePosixPath(path).name in {"Makefile", "Dockerfile", "CMakeLists.txt"},
        "需要源码、资源或文档相对路径",
    )
    return path


class Record(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class Author(Record):
    client: Label
    model: Label | None = None
    access: Literal["local", "mcp", "supplied"]


class Baseline(Record):
    branch: Label | None = None
    commit: ObjectID | None = None
    worktree: Literal["clean", "dirty", "unknown"]
    observation: Label | None = None


class Location(Record):
    path: Annotated[str, Field(min_length=1, max_length=214)]
    repository: Literal["Kiyori", "libraries/terminal"] = "Kiyori"
    symbol: Label | None = None
    startLine: Annotated[int, Field(ge=1, le=10_000_000)]
    endLine: Annotated[int, Field(ge=1, le=10_000_000)]
    role: Literal["cause", "entry", "related_logic", "test", "contract", "resource"] = "related_logic"
    source: Literal["commit", "workspace", "reported"] = "reported"
    commit: ObjectID | None = None
    fileSha256: Hash | None = None
    snippetSha256: Hash | None = None
    contextSha256: Hash | None = None
    leadSha256: Hash | None = None

    @model_validator(mode="after")
    def valid(self) -> Self:
        source_path(self.path)
        require(0 <= self.endLine - self.startLine < 1500, "行号倒置或区间超过 1500 行")
        require((self.fileSha256 is None) == (self.snippetSha256 is None), "文件和片段摘要应成对提供")
        require(not (self.contextSha256 or self.leadSha256) or self.snippetSha256, "上下文摘要需要片段摘要")
        if self.source == "workspace":
            require(self.fileSha256, "工作区定位应由本地采集文件和片段摘要")
        if self.repository == "libraries/terminal":
            require(not self.path.startswith("libraries/terminal/"), "子模块路径应相对子模块根")
        else:
            require(not self.path.startswith("libraries/terminal/"), "子模块需要单独的仓库标记与基线")
        return self


class Evidence(Record):
    method: Method
    observation: Text
    reference: Label | None = None
    environment: Label | None = None


class Relation(Record):
    target: UID
    type: Literal[
        "duplicate",
        "root_cause",
        "depends_on",
        "causes",
        "reviews",
        "supersedes",
        "regression",
        "conflicts",
        "related",
    ]
    reason: Text


class Interface(Record):
    page: Label
    navigation: Label
    before: Text
    desired: Text
    viewport: Label | None = None
    fontScale: Label | None = None
    theme: Literal["light", "dark", "both", "unknown"] = "unknown"
    interaction: Text | None = None
    accessibility: Text | None = None
    screenshot: Label | None = None
    copyBefore: Text | None = None
    copyAfter: Text | None = None


class Metric(Record):
    name: Label
    unit: Label
    method: Text
    environment: Label
    samples: Annotated[list[float], Field(max_length=500)] = Field(default_factory=list)
    target: float | None = None
    variant: Label | None = None
    abi: Label | None = None
    artifactSha256: Hash | None = None
    optimization: Label | None = None

    @model_validator(mode="after")
    def has_measure(self) -> Self:
        require(self.samples or self.target is not None, "指标必须提供测量值或明确的目标")
        return self


class Finding(Record):
    id: IssueID
    title: Label
    module: Label
    kind: Literal["bug", "risk", "ux", "improvement", "research", "test"]
    priority: Literal["P0", "P1", "P2", "P3", "未分级"]
    severity: Grade
    confidence: Literal["confirmed", "conditional", "hypothesis", "proposal"]
    audience: Annotated[
        list[Literal["user", "agent", "developer", "operator"]], Field(min_length=1, max_length=4)
    ]
    effort: Estimate = "unknown"
    regressionRisk: Estimate = "unknown"
    scenario: Text
    actual: Text
    expected: Text
    impact: Text
    steps: Items = Field(default_factory=list)
    evidence: Annotated[list[Evidence], Field(min_length=1, max_length=32)]
    cause: Text | None = None
    assumptions: Items = Field(default_factory=list)
    recommendation: Text
    avoid: Items = Field(default_factory=list)
    acceptance: List1
    pending: Items = Field(default_factory=list)
    locations: Annotated[list[Location], Field(max_length=64)] = Field(default_factory=list)
    locationLimit: Text | None = None
    relations: Annotated[list[Relation], Field(max_length=64)] = Field(default_factory=list)
    ui: Interface | None = None
    metrics: Annotated[list[Metric], Field(max_length=32)] = Field(default_factory=list)

    @model_validator(mode="after")
    def coherent(self) -> Self:
        methods = {e.method for e in self.evidence}
        require(len(set(self.audience)) == len(self.audience), "影响对象重复")
        require(self.locations or self.locationLimit, "无源码定位时需写明限制")
        require("source" not in methods or self.locations, "源码证据需要源码位置")
        require(
            self.confidence != "confirmed" or bool(methods - {"inference", "design", "user"}),
            "推断、设计建议或单独的用户反馈不能标为已确认",
        )
        require(
            self.confidence not in ("hypothesis", "conditional") or self.pending, "条件风险或假设须有待验证项"
        )
        require(
            len({(l.path, l.repository, l.startLine, l.endLine) for l in self.locations})
            == len(self.locations),
            "源码区间重复",
        )
        require(len({(r.target, r.type) for r in self.relations}) == len(self.relations), "关联记录重复")
        if "benchmark" in methods:
            require(any(m.samples for m in self.metrics), "测量证据需要实际样本，不能把预测作为实测")
        return self


class Section(Record):
    heading: Label
    text: Text


class Report(Record):
    schemaVersion: Literal["kiyori.review/1"]
    batch: Key
    title: Label
    project: Literal["Kiyori"]
    profile: Literal[
        "comprehensive",
        "code-review",
        "investigation",
        "ui-ux",
        "performance",
        "architecture",
        "black-box",
        "research",
        "verification",
        "acceptance",
    ]
    category: Literal["01", "02", "03", "04", "05", "06", "07", "08", "09", "10"]
    createdAt: Label
    agent: Author
    baseline: Baseline
    summary: Text
    scope: List1
    exclusions: Items
    scenarios: Items = Field(default_factory=list)
    tags: Annotated[list[Label], Field(max_length=24)] = Field(default_factory=list)
    sections: Annotated[list[Section], Field(max_length=36)] = Field(default_factory=list)
    findings: Annotated[list[Finding], Field(max_length=250)]
    order: Annotated[list[IssueID], Field(max_length=250)] = Field(default_factory=list)
    limits: Items
    related: Annotated[list[Key], Field(max_length=64)] = Field(default_factory=list)
    example: bool = False

    @model_validator(mode="after")
    def coherent(self) -> Self:
        calendar = parse_date(self.createdAt).astimezone(ZONE).strftime("%Y%m%d")
        require(self.batch[:8] == calendar, "编号开头应使用北京时间日期")
        require("\n" not in self.summary and len(self.summary) <= 600, "摘要须为单段且不超过 600 字")
        require(self.findings or self.sections, "没有问题时须提供正文说明，记录实际检查范围与结论")
        ids = {r.id for r in self.findings}
        require(len({k.casefold() for k in ids}) == len(self.findings), "批内编号重复，不区分大小写")
        require(
            set(self.order) <= ids and len(set(self.order)) == len(self.order),
            "建议处理顺序引用了未知或重复编号",
        )
        require(
            self.batch not in self.related and len(set(self.related)) == len(self.related),
            "关联批次不能重复或指向自身",
        )
        for item in self.findings:
            require(self.profile != "ui-ux" or item.ui, f"{item.id} 缺少 UI 场景")
            require(
                self.profile != "performance" or item.metrics or item.pending, f"{item.id} 缺少指标或待测说明"
            )
            for loc in item.locations:
                if loc.source == "commit":
                    require(
                        loc.commit or (self.baseline.commit and loc.repository == "Kiyori"),
                        f"{item.id} 缺少对应仓库的 Git 基线",
                    )
                    if loc.repository == "Kiyori" and loc.commit and self.baseline.commit:
                        require(loc.commit == self.baseline.commit, f"{item.id} 与报告基线不符")
            for relation in item.relations:
                require(relation.target != self.batch + "/" + item.id, "问题不可关联自身")
        return self


class Review(Record):
    uid: UID
    reviewer: Author
    verdict: Literal["supports", "disputes", "inconclusive", "resolved", "regressed"]
    baseline: Baseline
    evidence: Evidence
    note: Text
    pending: Items = Field(default_factory=list)

    @model_validator(mode="after")
    def coherent(self) -> Self:
        if self.verdict in ("resolved", "regressed"):
            require(
                self.evidence.method not in ("inference", "user", "design"),
                "已解决或回归结论须附可复核的依据",
            )
        return self


def parse(model, value):
    check_text(value)
    try:
        obj = model.model_validate(value)
    except ValidationError as err:
        parts = []
        for e in err.errors(include_input=False, include_url=False, include_context=False)[:12]:
            path = ".".join(
                str(v) if re.fullmatch(r"[a-zA-Z0-9_]+", str(v)) and len(str(v)) < 50 else "?"
                for v in e["loc"]
            )
            messages = {
                "missing": "缺少必填字段",
                "extra_forbidden": "不接受该字段",
                "string_too_short": "不能为空",
                "literal_error": "不在允许值中",
                "string_pattern_mismatch": "格式错误",
            }
            parts.append((path or "记录") + " · " + messages.get(e["type"], e["msg"]))
        raise ValueError(" / ".join(parts)) from None
    return obj


def parse_report(value, *, example=False, projected=False):
    if isinstance(value, (bytes, str)):
        value = decode(value)
    require(isinstance(value, dict), "请提交一个 JSON 对象")
    report = parse(Report, value)
    require(len(canonical(value)) <= MAX_BYTES, "报告超过 2 MB，请按专题拆分")
    require(example or not report.example, "示例仅可预检。请替换示例内容、编号并移除 example")
    if not example and not projected:
        require(
            not (
                report.batch.startswith("20260101-sample-")
                or report.agent.client == "示例客户端"
                or any(loc.path == "example/Example.kt" for f in report.findings for loc in f.locations)
            ),
            "请替换模板的批次、作者和示例路径后再提交",
        )
    return report
