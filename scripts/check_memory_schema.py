#!/usr/bin/env python3
"""檢查本倉官方記憶檔嘅編號、分類、必填欄同連結。唔經語言模型。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("需要 PyYAML：請先安裝 pyyaml，或使用已有環境。\n")
    sys.exit(2)

PACK_FILE = "PACK.md"
STATUS_FILE = "CURRENT_STATUS.md"
DECISION_FILE = "DECISIONS.md"

MEMORY_CATEGORIES = {
    "待確認": "PEND",
    "代碼已入、記憶未確認": "ALIGN",
    "Demo 暫用": "DEMO",
    "試行中": "TRIAL",
    "已知差距": "GAP",
    "開放問題": "Q",
    "理想／未做": "IDEA",
}
PREFIX_TO_CATEGORY = {v: k for k, v in MEMORY_CATEGORIES.items()}
DECISION_STATUSES = {"已拍板", "已駁回", "已取代"}
DECISION_SECTIONS = DECISION_STATUSES
ID_RE = re.compile(r"^(PEND|ALIGN|DEMO|TRIAL|GAP|Q|IDEA|DEC)-(\d{3})$")
REV_RE = re.compile(r"^v\d+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FENCE_RE = re.compile(
    r"^```(pack-meta|memory-item|decision-item)\s*$"
)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
LOCAL_URL_RE = re.compile(r"localhost|127\.0\.0\.1|0\.0\.0\.0")
PACK_META_OPEN_RE = re.compile(r"^```pack-meta\s*$")

ALLOWED_AREAS = {
    "攝取",
    "資料生命週期",
    "Artifact Registry",
    "Cloud Run",
    "API",
    "App",
    "CI/CD",
    "官方記憶",
    "審查流程",
    "Discord",
    "密鑰",
    "Terraform",
    "其他",
}

MEMORY_REQUIRED = ["id", "category", "who", "what", "area", "links", "revision"]
DECISION_REQUIRED = [
    "id",
    "status",
    "title",
    "date",
    "revision",
    "summary",
    "links",
    "supersedes",
    "superseded_by",
]


class CheckError(Exception):
    pass


def load_blocks(path: Path) -> list[tuple[str, int, dict, str]]:
    """Return (kind, start_line, data, section) for each fenced block."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    blocks = []
    i = 0
    section = ""
    while i < len(lines):
        heading = HEADING_RE.match(lines[i])
        if heading:
            section = heading.group(1).strip()
        m = FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        kind = m.group(1)
        start = i + 1
        i += 1
        body_lines = []
        while i < len(lines) and not lines[i].startswith("```"):
            body_lines.append(lines[i])
            i += 1
        if i >= len(lines) or not lines[i].startswith("```"):
            raise CheckError(f"{path.name}:{start}: {kind} 代碼塊未關閉")
        body = "\n".join(body_lines)
        try:
            data = yaml.safe_load(body)
        except yaml.YAMLError as exc:
            raise CheckError(f"{path.name}:{start}: YAML 無法解析：{exc}") from exc
        if not isinstance(data, dict):
            raise CheckError(f"{path.name}:{start}: {kind} 必須係一個對應表")
        blocks.append((kind, start, data, section))
        i += 1
    return blocks


def is_nonempty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def as_id_list(value: object) -> list[str] | None:
    if value is None:
        return []
    if not isinstance(value, list):
        return None
    if not all(isinstance(x, str) and x.strip() for x in value):
        return None
    return [x.strip() for x in value]


def loc(path: Path, line: int, item_id: str | None = None) -> str:
    suffix = f" ({item_id})" if item_id else ""
    return f"{path.name}:{line}{suffix}"



def normalize_related_decision(value: object) -> str | None:
    """Strip whitespace; treat missing, empty, or null as omitted."""
    if value is None:
        return None
    if not isinstance(value, str):
        return None
    text = value.strip()
    if text == "" or text == "null":
        return None
    return text


def related_decision_error(value: object, known_decision_ids: set[str]) -> str | None:
    """If related_decision is present, it must be an existing DEC-###. Field itself is optional."""
    if value is not None and not isinstance(value, str):
        return f"related_decision 必須係 DEC-### 編號，實際係 {value!r}"
    text = normalize_related_decision(value)
    if text is None:
        return None
    if not ID_RE.match(text) or not text.startswith("DEC-"):
        return f"related_decision 必須係 DEC-### 編號，實際係 {text}"
    if text not in known_decision_ids:
        return f"related_decision 指向唔存在嘅決策 {text}"
    return None


def pack_body_outside_meta(text: str) -> str:
    """Return PACK.md text with pack-meta fences removed, for visible-version checks."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        if PACK_META_OPEN_RE.match(lines[i]):
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                i += 1
            if i < len(lines) and lines[i].startswith("```"):
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def self_check() -> list[str]:
    """Small built-in checks; run as part of the normal invocation, no extra test runner."""
    failures: list[str] = []
    should_block = [
        "https://127.0.0.1/health",
        "https://0.0.0.0:8080/",
        "https://localhost/admin",
    ]
    should_allow = [
        "https://github.com/ChuiKinKeungKenny-2526/FYP-A05-jiance",
        "https://example.com/docs",
    ]
    for url in should_block:
        if not LOCAL_URL_RE.search(url):
            failures.append(f"self-check: 應拒絕本機網址但漏咗：{url}")
    for url in should_allow:
        if LOCAL_URL_RE.search(url):
            failures.append(f"self-check: 誤把公開網址當成本機：{url}")
    sample = (
        "```pack-meta\n"
        "pack_version: PACK-v9.9\n"
        "```\n"
        "\n"
        "**現行版本：PACK-v1.0**\n"
    )
    body = pack_body_outside_meta(sample)
    if "PACK-v9.9" in body:
        failures.append("self-check: pack-meta 入面嘅版本不應算正文出現")
    if "PACK-v1.0" not in body:
        failures.append("self-check: 正文可見版本應被計入")
    known_decs = {"DEC-001", "DEC-012"}
    if related_decision_error(None, known_decs) is not None:
        failures.append("self-check: 未填 related_decision 不應報錯")
    if related_decision_error("DEC-001", known_decs) is not None:
        failures.append("self-check: 已存在嘅 DEC-001 應通過")
    if related_decision_error("PEND-001", known_decs) is None:
        failures.append("self-check: 非 DEC 編號嘅 related_decision 應失敗")
    if related_decision_error("not-an-id", known_decs) is None:
        failures.append("self-check: 格式唔啱嘅 related_decision 應失敗")
    if related_decision_error("DEC-999", known_decs) is None:
        failures.append("self-check: 唔存在嘅 DEC 編號應失敗")
    if related_decision_error(" DEC-001 ", known_decs) is not None:
        failures.append("self-check: 前後空白嘅有效 DEC 應通過")
    rejected_sample = {"DEC-012"}
    padded = normalize_related_decision(" DEC-012 ")
    if padded != "DEC-012" or padded not in rejected_sample:
        failures.append("self-check: 前後空白嘅已駁回 DEC 應視為同一編號")
    if normalize_related_decision(None) is not None or normalize_related_decision("  ") is not None:
        failures.append("self-check: 空白或未填嘅 related_decision 應視為省略")
    return failures


def check_links(
    path: Path,
    line: int,
    item_id: str,
    links: object,
    root: Path,
    known_ids: set[str],
    errors: list[str],
) -> None:
    if not isinstance(links, list):
        errors.append(f"{loc(path, line, item_id)}: links 必須係清單")
        return
    for raw in links:
        if not isinstance(raw, str) or not raw.strip():
            errors.append(f"{loc(path, line, item_id)}: links 內有空白或非字串項目")
            continue
        link = raw.strip()
        if link.startswith("http://"):
            errors.append(f"{loc(path, line, item_id)}: 唔接受未加密網址：{link}")
            continue
        if link.startswith("https://"):
            if LOCAL_URL_RE.search(link):
                errors.append(f"{loc(path, line, item_id)}: 唔接受本機網址：{link}")
            continue
        target = link.split("#", 1)[0].strip()
        if not target:
            continue
        if ID_RE.match(target):
            if target not in known_ids:
                errors.append(
                    f"{loc(path, line, item_id)}: 連結編號搵唔到：{target}"
                )
            continue
        file_path = root / target
        if not file_path.exists():
            errors.append(
                f"{loc(path, line, item_id)}: 連結檔案不存在：{target}"
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="檢查 FYP-A05 檢測倉官方記憶檔格式（唔經模型）。"
    )
    parser.add_argument(
        "--root",
        default=".",
        help="倉庫根目錄（預設為當前目錄）",
    )
    args = parser.parse_args()
    self_failures = self_check()
    if self_failures:
        print("格式檢查腳本自檢失敗：", file=sys.stderr)
        for item in self_failures:
            print(f"- {item}", file=sys.stderr)
        return 2
    root = Path(args.root).resolve()
    errors: list[str] = []

    pack_path = root / PACK_FILE
    status_path = root / STATUS_FILE
    decision_path = root / DECISION_FILE
    for required in (pack_path, status_path, decision_path):
        if not required.is_file():
            errors.append(f"缺少必要檔案：{required.name}")
    if errors:
        for item in errors:
            print(item, file=sys.stderr)
        return 1

    try:
        pack_blocks = load_blocks(pack_path)
        status_blocks = load_blocks(status_path)
        decision_blocks = load_blocks(decision_path)
    except CheckError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    pack_metas = [b for b in pack_blocks if b[0] == "pack-meta"]
    if len(pack_metas) != 1:
        errors.append(f"{PACK_FILE}: 必須剛好有一個 pack-meta 區塊")
    else:
        _, line, meta, _ = pack_metas[0]
        version = meta.get("pack_version")
        if not is_nonempty_str(version):
            errors.append(f"{loc(pack_path, line)}: pack_version 必填")
        elif not re.fullmatch(r"PACK-v\d+\.\d+", str(version).strip()):
            errors.append(
                f"{loc(pack_path, line)}: pack_version 格式應為 PACK-v主.次，實際係 {version}"
            )
        issued = meta.get("issued_on")
        if not is_nonempty_str(issued) or not DATE_RE.match(str(issued).strip()):
            errors.append(f"{loc(pack_path, line)}: issued_on 必須係 YYYY-MM-DD")
        files = meta.get("required_files")
        if not isinstance(files, list) or not files:
            errors.append(f"{loc(pack_path, line)}: required_files 必須係非空清單")
        else:
            for rel in files:
                if not isinstance(rel, str) or not (root / rel).exists():
                    errors.append(
                        f"{loc(pack_path, line)}: required_files 缺少檔案：{rel}"
                    )
        pack_text = pack_path.read_text(encoding="utf-8")
        pack_body = pack_body_outside_meta(pack_text)
        if is_nonempty_str(version) and str(version).strip() not in pack_body:
            errors.append(f"{PACK_FILE}: 正文未出現 pack_version {version}")

    memory_items: list[tuple[Path, int, dict, str]] = []
    decision_items: list[tuple[Path, int, dict, str]] = []
    for kind, line, data, section in status_blocks:
        if kind != "memory-item":
            errors.append(f"{loc(status_path, line)}: 現況板只接受 memory-item")
            continue
        memory_items.append((status_path, line, data, section))
    for kind, line, data, section in decision_blocks:
        if kind != "decision-item":
            errors.append(f"{loc(decision_path, line)}: 決策檔只接受 decision-item")
            continue
        decision_items.append((decision_path, line, data, section))
    for kind, line, _, _ in pack_blocks:
        if kind != "pack-meta":
            errors.append(f"{loc(pack_path, line)}: PACK.md 只接受 pack-meta 區塊")

    known_ids: set[str] = set()
    id_owner: dict[str, str] = {}

    def register_id(path: Path, line: int, item_id: object) -> str | None:
        if not is_nonempty_str(item_id) or not ID_RE.match(str(item_id).strip()):
            errors.append(
                f"{loc(path, line)}: id 格式必須係 前綴-三位數字，實際係 {item_id!r}"
            )
            return None
        item_id = str(item_id).strip()
        if item_id in known_ids:
            errors.append(
                f"{loc(path, line, item_id)}: 編號重複，已見於 {id_owner[item_id]}"
            )
            return item_id
        known_ids.add(item_id)
        id_owner[item_id] = loc(path, line, item_id)
        return item_id

    parsed_memory: list[tuple[Path, int, dict, str, str]] = []
    for path, line, data, section in memory_items:
        item_id = register_id(path, line, data.get("id"))
        if item_id:
            parsed_memory.append((path, line, data, section, item_id))
    parsed_decisions: list[tuple[Path, int, dict, str, str]] = []
    for path, line, data, section in decision_items:
        item_id = register_id(path, line, data.get("id"))
        if item_id:
            parsed_decisions.append((path, line, data, section, item_id))

    for path, line, data, section, item_id in parsed_memory:
        missing = [k for k in MEMORY_REQUIRED if k not in data]
        if missing:
            errors.append(
                f"{loc(path, line, item_id)}: 缺少必填欄：{', '.join(missing)}"
            )
        category = data.get("category")
        if category not in MEMORY_CATEGORIES:
            errors.append(
                f"{loc(path, line, item_id)}: 不接受嘅 category：{category!r}"
            )
        else:
            expected_prefix = MEMORY_CATEGORIES[category]
            if not item_id.startswith(expected_prefix + "-"):
                errors.append(
                    f"{loc(path, line, item_id)}: 編號前綴應為 {expected_prefix}，以符合 {category}"
                )
            if section != category:
                errors.append(
                    f"{loc(path, line, item_id)}: 出現喺「{section}」節，但 category 係「{category}」"
                )
        for field in ("who", "what", "area"):
            if not is_nonempty_str(data.get(field)):
                errors.append(f"{loc(path, line, item_id)}: {field} 必填且不能空白")
        if is_nonempty_str(data.get("area")) and data["area"].strip() not in ALLOWED_AREAS:
            errors.append(
                f"{loc(path, line, item_id)}: 不接受嘅 area：{data['area']!r}"
            )
        if not is_nonempty_str(data.get("revision")) or not REV_RE.match(
            str(data.get("revision")).strip()
        ):
            errors.append(
                f"{loc(path, line, item_id)}: revision 必須係 v 加數字，例如 v1"
            )
        until_when = data.get("until_when")
        if category == "Demo 暫用":
            if not is_nonempty_str(until_when):
                errors.append(
                    f"{loc(path, line, item_id)}: Demo 暫用必須填 until_when（用到幾時）"
                )
        elif until_when not in (None, "", "null"):
            if not is_nonempty_str(until_when):
                errors.append(
                    f"{loc(path, line, item_id)}: until_when 若有值必須係字串，或用 null"
                )
        check_links(path, line, item_id, data.get("links"), root, known_ids, errors)
        if data.get("revert_remaining") not in (None, True, False):
            errors.append(
                f"{loc(path, line, item_id)}: revert_remaining 只可以係 true／false 或省略"
            )

    decisions_by_id: dict[str, dict] = {}
    for path, line, data, section, item_id in parsed_decisions:
        decisions_by_id[item_id] = data
        missing = [k for k in DECISION_REQUIRED if k not in data]
        if missing:
            errors.append(
                f"{loc(path, line, item_id)}: 缺少必填欄：{', '.join(missing)}"
            )
        if not item_id.startswith("DEC-"):
            errors.append(f"{loc(path, line, item_id)}: 決策編號前綴必須係 DEC")
        status = data.get("status")
        if status not in DECISION_STATUSES:
            errors.append(f"{loc(path, line, item_id)}: 不接受嘅 status：{status!r}")
        elif section != status:
            errors.append(
                f"{loc(path, line, item_id)}: 出現喺「{section}」節，但 status 係「{status}」"
            )
        for field in ("title", "summary"):
            if not is_nonempty_str(data.get(field)):
                errors.append(f"{loc(path, line, item_id)}: {field} 必填且不能空白")
        date = data.get("date")
        if not is_nonempty_str(date) or not DATE_RE.match(str(date).strip()):
            errors.append(f"{loc(path, line, item_id)}: date 必須係 YYYY-MM-DD")
        if not is_nonempty_str(data.get("revision")) or not REV_RE.match(
            str(data.get("revision")).strip()
        ):
            errors.append(
                f"{loc(path, line, item_id)}: revision 必須係 v 加數字，例如 v1"
            )
        if as_id_list(data.get("supersedes")) is None:
            errors.append(f"{loc(path, line, item_id)}: supersedes 必須係編號清單")
        superseded_by = data.get("superseded_by")
        if superseded_by is not None and not is_nonempty_str(superseded_by):
            errors.append(
                f"{loc(path, line, item_id)}: superseded_by 必須係編號或 null"
            )
        if status != "已取代" and superseded_by not in (None,):
            errors.append(
                f"{loc(path, line, item_id)}: 只有已取代紀錄先可以填 superseded_by"
            )
        if status == "已取代" and not is_nonempty_str(superseded_by):
            errors.append(
                f"{loc(path, line, item_id)}: 已取代紀錄必須填 superseded_by"
            )
        check_links(path, line, item_id, data.get("links"), root, known_ids, errors)

    for path, line, data, section, item_id in parsed_decisions:
        supersedes = as_id_list(data.get("supersedes")) or []
        for old_id in supersedes:
            if old_id not in known_ids:
                errors.append(
                    f"{loc(path, line, item_id)}: supersedes 指向唔存在嘅 {old_id}"
                )
                continue
            if not old_id.startswith("DEC-"):
                errors.append(
                    f"{loc(path, line, item_id)}: supersedes 只能指向 DEC 編號"
                )
                continue
            old = decisions_by_id.get(old_id)
            if not old:
                continue
            if old.get("superseded_by") != item_id:
                errors.append(
                    f"{loc(path, line, item_id)}: {old_id} 嘅 superseded_by 應為 {item_id}"
                )
            if old.get("status") != "已取代":
                errors.append(
                    f"{loc(path, line, item_id)}: 被取代嘅 {old_id} 狀態應為已取代"
                )
        superseded_by = data.get("superseded_by")
        if is_nonempty_str(superseded_by):
            new_id = str(superseded_by).strip()
            if new_id not in known_ids:
                errors.append(
                    f"{loc(path, line, item_id)}: superseded_by 指向唔存在嘅 {new_id}"
                )
            else:
                new = decisions_by_id.get(new_id, {})
                new_supersedes = as_id_list(new.get("supersedes")) or []
                if item_id not in new_supersedes:
                    errors.append(
                        f"{loc(path, line, item_id)}: {new_id} 嘅 supersedes 應包含 {item_id}"
                    )

    decision_ids = {item_id for _, _, _, _, item_id in parsed_decisions}
    rejected_ids = {
        item_id
        for _, _, data, _, item_id in parsed_decisions
        if data.get("status") == "已駁回"
    }
    for path, line, data, section, item_id in parsed_memory:
        rel_err = related_decision_error(data.get("related_decision"), decision_ids)
        if rel_err:
            errors.append(f"{loc(path, line, item_id)}: {rel_err}")
        links = data.get("links") if isinstance(data.get("links"), list) else []
        mentioned = {
            str(x).strip()
            for x in links
            if isinstance(x, str) and str(x).strip() in rejected_ids
        }
        rel_id = normalize_related_decision(data.get("related_decision"))
        if rel_id is not None and rel_id in rejected_ids:
            mentioned.add(rel_id)
        if mentioned and not data.get("revert_remaining") is True:
            errors.append(
                f"{loc(path, line, item_id)}: 已駁回項目唔應留喺現況板，"
                "除非 revert_remaining 為 true，而且仲有代碼要改返"
            )

    if errors:
        print(f"格式檢查失敗，共 {len(errors)} 項：", file=sys.stderr)
        for item in errors:
            print(f"- {item}", file=sys.stderr)
        return 1

    print(
        "格式檢查通過："
        f" pack={pack_path.name}"
        f" memory_items={len(parsed_memory)}"
        f" decisions={len(parsed_decisions)}"
        f" unique_ids={len(known_ids)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
