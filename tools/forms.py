"""Render a single reviewed JSON submission and create the portable example catalogue."""

from __future__ import annotations

import re
from archive_store import json_bytes, require
from standard import (
    ZONE,
    PROFILES,
    REVISION,
    KINDS,
    EVIDENCE,
    CONFIDENCE,
    LINKS,
    Report,
    Finding,
    Review,
    Relation,
    parse_date,
    parse_report,
)

AUDIENCE = {"user": "用户", "agent": "Agent", "developer": "开发者", "operator": "运维人员"}
RISK = {"low": "低", "medium": "中", "high": "高", "unknown": "未知"}
SEVERITY = {
    "critical": "严重",
    "major": "重大",
    "moderate": "一般",
    "minor": "轻微",
    "informational": "信息",
    "unknown": "未知",
}
INTERFACE = {
    "page": "页面",
    "navigation": "路径",
    "before": "原状态",
    "desired": "目标状态",
    "viewport": "窗口",
    "fontScale": "字体倍率",
    "theme": "主题",
    "interaction": "交互",
    "accessibility": "无障碍",
    "screenshot": "脱敏截图编号",
    "copyBefore": "原文案",
    "copyAfter": "建议文案",
}


def display_baseline(b):
    parts = [
        b.commit,
        b.branch,
        {"clean": "干净", "dirty": "有未提交修改", "unknown": "工作区状态未知"}[b.worktree],
        b.observation,
    ]
    return " · ".join(t for t in parts if t)


def loc_label(loc):
    prefix = "" if loc.repository == "Kiyori" else loc.repository + "/"
    return f"{prefix}{loc.path}:{loc.startLine}-{loc.endLine}"


def fields(f):
    values = {
        "影响对象": "、".join(AUDIENCE[v] for v in f.audience),
        "场景": f.scenario,
        "操作步骤": "\n".join(f"{i}. {v}" for i, v in enumerate(f.steps, 1)),
        "当前行为": f.actual,
        "预期行为": f.expected,
        "影响": f.impact,
        "证据": "\n".join(
            " · ".join(x for x in [EVIDENCE[v.method], v.observation, v.environment, v.reference] if x)
            for v in f.evidence
        ),
        "位置": "\n".join(" · ".join(x for x in [loc_label(v), v.symbol, v.role] if x) for v in f.locations),
        "定位限制": f.locationLimit,
        "根因分析": f.cause,
        "假设与条件": "\n".join(f.assumptions),
        "修改建议": f.recommendation,
        "避免的改法": "\n".join(f.avoid),
        "验收标准": "\n".join(f.acceptance),
        "未验证": "\n".join(f.pending),
    }
    if f.ui:
        values["界面与交互"] = "\n".join(
            INTERFACE[k] + " · " + v for k, v in f.ui.model_dump(exclude_none=True).items()
        )
    if f.metrics:
        metrics = []
        for m in f.metrics:
            vals = "、".join(f"{s:g}" for s in m.samples)
            result = "实测 " + vals + " " + m.unit if vals else "尚未测量"
            if m.target is not None:
                result += f" · 目标 {m.target:g} {m.unit}"
            metrics.append(
                " · ".join(
                    x
                    for x in (
                        m.name,
                        result,
                        m.method,
                        m.environment,
                        m.variant,
                        m.abi,
                        m.artifactSha256,
                        m.optimization,
                    )
                    if x
                )
            )
        values["指标与样本"] = "\n".join(metrics)
    if f.relations:
        values["相关记录"] = "\n".join(f"{LINKS[r.type]} · {r.target} · {r.reason}" for r in f.relations)
    return {k: v for k, v in values.items() if v}


def literal(value):
    # Treat text as evidence, even when it resembles a heading, URL or image in Markdown.
    return (
        re.sub(r"([\\\x60*{}\[\]()#<>!|_~+&])", r"\\\1", value)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "  \n　")
    )


def render(report):
    lines = ["# " + literal(report.title), ""]

    def section(title, items):
        if items:
            lines.extend(["## " + literal(title), "", *["- " + literal(v) for v in items], ""])

    profile = PROFILES[report.profile][0]
    attribution = " · ".join(v for v in (report.agent.client, report.agent.model, report.agent.access) if v)
    lines.extend([literal(report.summary), ""])
    section(
        "观察范围与基线",
        [
            profile + " · " + report.batch,
            report.createdAt,
            attribution,
            display_baseline(report.baseline),
            *report.scope,
        ],
    )
    section("未检查的范围", report.exclusions)
    section("用户与 Agent 场景", report.scenarios)
    section("推荐处理顺序", report.order)
    for s in report.sections:
        lines.extend(["## " + literal(s.heading), "", literal(s.text), ""])
    if report.findings:
        lines.extend(["## 审查记录", ""])
    for item in report.findings:
        lines.extend(
            [
                f"### {item.id} · {item.priority} · {literal(item.title)}",
                "",
                " · ".join(
                    [
                        literal(item.module),
                        KINDS[item.kind],
                        SEVERITY[item.severity],
                        CONFIDENCE[item.confidence],
                        "成本" + RISK[item.effort],
                        "回归风险" + RISK[item.regressionRisk],
                    ]
                ),
                "",
            ]
        )
        for key, val in fields(item).items():
            lines.extend(["**" + key + "**　" + literal(val), ""])
    section("验证边界与剩余风险", report.limits)
    section("关联批次", report.related)
    body = "\n".join(lines).rstrip() + "\n"
    # A single field can render several physical lines. Count the final text, not list entries.
    positions = {
        m[1]: i
        for i, s in enumerate(body.splitlines(), 1)
        if (m := re.match(r"^### ([A-Za-z][A-Za-z0-9_-]*) · ", s))
    }
    require(set(positions) == {f.id for f in report.findings}, "生成正文与记录编号不符")
    return body.encode("utf-8"), positions


def package(report):
    stamp = parse_date(report.createdAt).astimezone(ZONE).date().isoformat()
    profile, kind, _ = PROFILES[report.profile]
    md, _ = render(report)
    rec = dict(
        schema=1,
        id=report.batch,
        date=stamp,
        category=report.category,
        folder=report.batch[9:],
        title=report.title,
        summary=report.summary,
        kind=kind,
        source="Agent/" + report.agent.client,
        baseline=display_baseline(report.baseline),
        note=profile + " · " + report.agent.client + " · 结论以观察时的基线和证据为准。",
        tags=list(dict.fromkeys([profile, *report.tags])),
        links=report.related,
        parser="review-v1",
        expected=len(report.findings),
        documents=[dict(path="report.md", title=report.title, origin="generated", source="report.json")],
    )
    return rec, {
        "report.json": json_bytes(report.model_dump(mode="json", exclude_unset=True)),
        "report.md": md,
    }


def extract_standard(rec, data):
    report = parse_report(data["report.json"], projected=True)
    canonical, content = package(report)
    require({k: v for k, v in rec.items() if k != "files"} == canonical, "标准报告与元数据不一致")
    require(data == content, "报告正文或数据与输入不一致，请依据保留的 JSON 核对")
    _, positions = render(report)
    for f in report.findings:
        yield dict(
            id=f.id,
            title=f.title,
            document="report.md",
            line=positions[f.id],
            priority=f.priority,
            topic=f.module,
            evidence="、".join(dict.fromkeys(EVIDENCE[e.method] for e in f.evidence)),
            details=fields(f),
            locations=[loc_label(x) for x in f.locations],
            reviewData={
                "kind": f.kind,
                "severity": f.severity,
                "confidence": f.confidence,
                "audience": f.audience,
                "effort": f.effort,
                "regressionRisk": f.regressionRisk,
                "methods": list(dict.fromkeys(e.method for e in f.evidence)),
                "author": report.agent.model_dump(),
                "profile": report.profile,
                "baselineInfo": report.baseline.model_dump(),
                "references": [v.model_dump(exclude_none=True) for v in f.locations],
                "links": [v.model_dump() for v in f.relations],
            },
        )


EXAMPLES = {
    "comprehensive": (
        "任务中断后的恢复体验",
        "跨模块",
        "恢复任务时操作进度缺失",
        "risk",
        "source",
        "逐模块核对宿主、界面与持久化的边界",
    ),
    "code-review": (
        "源码审查",
        "文件管理",
        "同名输入的判定范围不完整",
        "bug",
        "source",
        "跟踪入口、状态所有者与最终写入点",
    ),
    "investigation": (
        "异常路径调查",
        "任务队列",
        "取消后旧回调仍可推进队列",
        "risk",
        "unit",
        "分别注明触发条件、时间线与排除项",
    ),
    "ui-ux": (
        "窄屏交互评审",
        "文件选择器",
        "长文件名遮住确认按钮",
        "ux",
        "design",
        "列出设备、显示状态、字体、动效和读屏条件",
    ),
    "performance": (
        "启动与包体测量",
        "启动",
        "冷启动阶段存在额外等待",
        "improvement",
        "benchmark",
        "分别保留制品身份、原始样本、方法和预期收益",
    ),
    "architecture": (
        "状态所有权评审",
        "会话",
        "恢复标志由两个组件同时维护",
        "risk",
        "source",
        "列出写入者、读取者和生命周期",
    ),
    "black-box": (
        "工具黑盒测试",
        "工具调用",
        "同名输入产生不同返回结果",
        "test",
        "device",
        "只陈述外部可见的输入输出与设备条件",
    ),
    "research": (
        "技术可行性",
        "数据存储",
        "候选方案的离线能力值得验证",
        "research",
        "document",
        "使用相同评估条件对照各候选方案与出处",
    ),
    "verification": (
        "独立复核",
        "会话",
        "原问题在受限样本下仍需复现",
        "test",
        "unit",
        "关联原 UID，分别记录支持和反对证据",
    ),
    "acceptance": (
        "回归验收",
        "数据恢复",
        "部分路径仍缺现场验收",
        "test",
        "integration",
        "列出通过、失败、未覆盖及受阻的场景",
    ),
}


def template(profile):
    require(profile in PROFILES, "不支持的报告类型")
    title, module, headline, kind, method, focus = EXAMPLES[profile]
    f = dict(
        id="SAMPLE-01",
        title=headline,
        module=module,
        kind=kind,
        priority="P2",
        severity="moderate",
        confidence="conditional",
        audience=["user", "agent"],
        effort="unknown",
        regressionRisk="unknown",
        scenario="说明入口、操作人及其任务",
        actual="填写真实观察",
        expected="填写可验证的期望结果",
        impact="说明受影响数据、用户或流程",
        steps=["准备输入与环境", "执行操作并记录结果"],
        evidence=[
            dict(
                method=method,
                observation="替换为可复核的脱敏证据",
                reference="样本一",
                environment="标记版本与环境",
            )
        ],
        assumptions=["列明尚未排除的其他原因"],
        recommendation="说明修改范围、状态所有者与兼容约束",
        acceptance=["写出验证步骤与成功条件", "补充失败、并发或恢复路径"],
        pending=["注明尚缺的实验"],
    )
    if method == "source":
        f["locations"] = [
            dict(
                repository="Kiyori",
                path="example/Example.kt",
                startLine=12,
                endLine=18,
                symbol="Example.check",
                role="related_logic",
                source="reported",
            )
        ]
    else:
        f["locationLimit"] = "只有该次观察材料，未获取源码位置"
    if profile == "ui-ux":
        f["ui"] = dict(
            page="选择页",
            navigation="主页 → 文件 → 选择",
            before="操作被裁切",
            desired="长标题换行并保留可点击区域",
            viewport="360 × 800 dp",
            fontScale="1.3",
            theme="dark",
            interaction="触控及键盘导航",
            accessibility="检查读屏焦点",
        )
    if profile == "performance":
        f["metrics"] = [
            dict(
                name="冷启动首帧",
                unit="ms",
                samples=[650, 680, 670],
                target=600,
                variant="示例构建",
                abi="arm64-v8a",
                method="同一设备强制停止后启动三次，记录每次耗时",
                environment="合成样本",
                optimization="注明压缩和混淆开关",
            )
        ]
    d = dict(
        schemaVersion=REVISION,
        batch="20260101-sample-" + profile,
        project="Kiyori",
        category=PROFILES[profile][2],
        profile=profile,
        example=True,
        title="示例 · " + title,
        createdAt="2026-01-01T12:00:00+08:00",
        agent=dict(client="示例客户端", model=None, access="supplied"),
        baseline=dict(worktree="unknown"),
        summary=focus,
        scope=["本次真实覆盖的范围"],
        exclusions=["没有读取的范围"],
        tags=[module],
        scenarios=["用户入口与 Agent 触发条件"],
        sections=[dict(heading="检查方法", text=focus)],
        findings=[f],
        order=[f["id"]],
        limits=["示例中的数据和路径均为虚构，提交前替换全部示例并去掉 example 标记"],
        related=[],
    )
    return parse_report(d, example=True).model_dump(exclude_unset=True)


def schemas():
    from standard import Location
    from service import EvidenceInput

    for name, typ in [
        ("report", Report),
        ("finding", Finding),
        ("review", Review),
        ("relation", Relation),
        ("location", Location),
        ("evidence", EvidenceInput),
    ]:
        obj = typ.model_json_schema()
        obj.update(
            {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:kiyori:" + name + ":1"}
        )
        yield f"_specs/schemas/{name}-v1.schema.json", json_bytes(obj)


def assets():
    yield from schemas()
    from service import TOOLS, describe

    yield (
        "_specs/tools-v1.json",
        json_bytes(
            {
                "version": REVISION,
                "tools": [
                    dict(describe(k, t), mode=t.mode, needsSource=t.needs_source) for k, t in TOOLS.items()
                ],
            }
        ),
    )
    for key in PROFILES:
        yield f"_templates/{key}/report.json", json_bytes(template(key))
