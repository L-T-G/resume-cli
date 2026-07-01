import re
from typing import List, Optional

from resume_cli.models import Education, ResumeInfo, TokenUsage


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_PATTERN = re.compile(r"(?:\+?\d[\d\s-]{7,}\d)")
LABEL_PATTERNS = {
    "name": [
        re.compile(r"(?:姓名|Name)[:：\s]+([^\s,，|｜/]{2,30})", re.IGNORECASE),
    ],
    "city": [
        re.compile(r"(?:所在城市|城市|现居地|所在地|City)[:：\s]+([^\s,，|｜/]{2,30})", re.IGNORECASE),
    ],
}
KNOWN_CITIES = [
    "北京",
    "上海",
    "深圳",
    "广州",
    "杭州",
    "南京",
    "成都",
    "武汉",
    "西安",
    "苏州",
    "天津",
    "重庆",
    "长沙",
    "郑州",
    "合肥",
    "青岛",
    "厦门",
    "宁波",
]
SKILL_KEYWORDS = [
    "Python",
    "Golang",
    "Go",
    "Java",
    "JavaScript",
    "TypeScript",
    "React",
    "Vue",
    "Next.js",
    "Node.js",
    "FastAPI",
    "Django",
    "Flask",
    "Spring",
    "MySQL",
    "PostgreSQL",
    "Redis",
    "MongoDB",
    "Docker",
    "Kubernetes",
    "Linux",
    "Git",
    "OpenAI",
    "Claude",
    "DeepSeek",
    "LLM",
    "RAG",
    "Agent",
    "LangChain",
    "PyTorch",
    "TensorFlow",
]
EDUCATION_LINE_PATTERN = re.compile(
    r"(?P<school>[\u4e00-\u9fa5A-Za-z\s]*(?:大学|学院|University|College))"
    r".{0,30}?"
    r"(?P<degree>本科|硕士|博士|学士|研究生|Bachelor|Master|PhD)?"
    r".{0,30}?"
    r"(?P<major>[\u4e00-\u9fa5A-Za-z\s]*(?:计算机|软件|人工智能|数据|数学|物理|化学|生物|工程|Science|Engineering|Computer)[\u4e00-\u9fa5A-Za-z\s]*)?",
    re.IGNORECASE,
)


def mock_extract_resume_info(resume_text: str) -> ResumeInfo:
    email_match = EMAIL_PATTERN.search(resume_text)
    phone_match = PHONE_PATTERN.search(resume_text)

    return ResumeInfo(
        name=_extract_name(resume_text),
        phone=phone_match.group(0).strip() if phone_match else "",
        email=email_match.group(0).strip() if email_match else "",
        city=_extract_city(resume_text),
        education=_extract_education(resume_text),
        skills=_extract_skills(resume_text),
    )


def mock_token_usage() -> TokenUsage:
    return TokenUsage(input_tokens=0, output_tokens=0)


def _extract_name(text: str) -> str:
    labeled_name = _first_labeled_value(text, "name")
    if labeled_name:
        return labeled_name

    for line in _clean_lines(text)[:8]:
        if _looks_like_name(line):
            return line
    return ""


def _extract_city(text: str) -> str:
    labeled_city = _first_labeled_value(text, "city")
    if labeled_city:
        return labeled_city

    for city in KNOWN_CITIES:
        if city in text:
            return city
    return ""


def _extract_education(text: str) -> List[Education]:
    education: List[Education] = []
    seen_schools = set()

    for line in _clean_lines(text):
        if not any(keyword in line for keyword in ["大学", "学院", "University", "College"]):
            continue

        match = EDUCATION_LINE_PATTERN.search(line)
        if not match:
            continue

        school = _normalize(match.group("school"))
        if not school or school in seen_schools:
            continue

        seen_schools.add(school)
        education.append(
            Education(
                school=school,
                major=_normalize(match.group("major") or ""),
                degree=_normalize(match.group("degree") or _degree_from_text(line)),
                graduation_time=_extract_graduation_time(line),
            )
        )

    return education


def _extract_skills(text: str) -> List[str]:
    found = []
    lower_text = text.lower()
    for skill in SKILL_KEYWORDS:
        if skill.lower() in lower_text and skill not in found:
            found.append(skill)
    return found


def _first_labeled_value(text: str, field: str) -> str:
    for pattern in LABEL_PATTERNS[field]:
        match = pattern.search(text)
        if match:
            return _normalize(match.group(1))
    return ""


def _clean_lines(text: str) -> List[str]:
    return [_normalize(line) for line in text.splitlines() if _normalize(line)]


def _looks_like_name(line: str) -> bool:
    if len(line) < 2 or len(line) > 20:
        return False
    if any(char.isdigit() for char in line):
        return False
    blocked_words = ["简历", "个人", "求职", "邮箱", "电话", "教育", "项目", "技能"]
    if any(word in line for word in blocked_words):
        return False
    return bool(re.fullmatch(r"[\u4e00-\u9fa5]{2,4}|[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}", line))


def _degree_from_text(line: str) -> str:
    for degree in ["博士", "硕士", "研究生", "本科", "学士", "PhD", "Master", "Bachelor"]:
        if degree.lower() in line.lower():
            return degree
    return ""


def _extract_graduation_time(line: str) -> str:
    match = re.search(r"(?:毕业时间|毕业|Graduation)?[:：\s]*(20\d{2}(?:[./-]\d{1,2})?)", line)
    return match.group(1) if match else ""


def _normalize(value: Optional[str]) -> str:
    return re.sub(r"\s+", " ", value or "").strip(" ,，|｜/")
