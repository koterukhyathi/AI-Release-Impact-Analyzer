import os
import re
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

import streamlit as st

# Optional .env support. If python-dotenv is installed, environment variables are loaded from .env.
try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# Optional OpenAI support if OPENAI_API_KEY is present and openai is installed.
try:
    import openai
except ImportError:
    openai = None

if load_dotenv:
    load_dotenv(dotenv_path=Path(".env"))

MODULES = [
    "Portfolio",
    "Balances",
    "Positions",
    "Account Selector",
    "Trade Restrictions",
    "Margin",
    "Options",
    "Watchlist",
    "Login",
    "Accessibility",
    "API / Networking",
    "Regression Testing",
]

RISK_LABELS = {
    1: "Low",
    2: "Minor",
    3: "Medium",
    4: "High",
    5: "Critical",
}

SAMPLE_INPUT = (
    "Added Trade Restrictions service for margin accounts. "
    "Updated balances API from GraphQL to REST. "
    "Modified account selector behavior in Portfolio tab. "
    "Added sorting persistence for positions list."
)

HISTORICAL_PATTERNS = [
    {
        "title": "Trade Restrictions and Margin Impact",
        "description": (
            "Trade Restrictions changes usually affect Portfolio, Balances, Margin, and trading eligibility. "
            "Verify margin-account rules, authorization paths, and backend policy enforcement."
        ),
        "modules": ["Portfolio", "Balances", "Margin", "Trade Restrictions"],
        "keywords": ["trade restrictions", "margin", "authorization", "eligibility", "policy"],
    },
    {
        "title": "Account Selector Multi-Account Behavior",
        "description": (
            "Account Selector changes require testing multi-account switching and selected account persistence. "
            "Include state retention across refresh and feature-flag variations."
        ),
        "modules": ["Account Selector", "Portfolio", "Login"],
        "keywords": ["account selector", "multi-account", "persistence", "switching", "session"],
    },
    {
        "title": "Balances API Migration",
        "description": (
            "Balances API migration requires testing cash, margin, retirement, and error states. "
            "Confirm API contract, data shape, and telemetry around failed responses."
        ),
        "modules": ["Balances", "API / Networking"],
        "keywords": ["balances api", "migration", "graphql", "rest", "error states"],
    },
    {
        "title": "Positions Sorting and Persistence",
        "description": (
            "Positions sorting changes require testing sort order, persistence, empty states, and accessibility labels. "
            "Verify that sorting survives restart and works for multiple asset classes."
        ),
        "modules": ["Positions", "Accessibility", "Portfolio"],
        "keywords": ["sorting", "persistence", "empty positions", "accessibility", "sort order"],
    },
    {
        "title": "Accessibility Behavior Validation",
        "description": (
            "Accessibility changes require VoiceOver, focus order, dynamic type, and screen reader validation. "
            "Verify that UI controls are reachable and announced correctly."
        ),
        "modules": ["Accessibility", "Login", "Account Selector"],
        "keywords": ["accessibility", "voiceover", "screen reader", "focus order", "dynamic type"],
    },
]

KEYWORD_MODULE_MAP = {
    "portfolio": "Portfolio",
    "balances": "Balances",
    "positions": "Positions",
    "account selector": "Account Selector",
    "trade restrictions": "Trade Restrictions",
    "margin": "Margin",
    "options": "Options",
    "watchlist": "Watchlist",
    "login": "Login",
    "authentication": "Login",
    "accessibility": "Accessibility",
    "api": "API / Networking",
    "graphql": "API / Networking",
    "rest": "API / Networking",
    "network": "API / Networking",
    "regression": "Regression Testing",
    "feature flag": "Regression Testing",
    "sorting": "Positions",
    "sort order": "Positions",
    "persistence": "Positions",
    "empty states": "Positions",
    "money movement": "Balances",
    "trade": "Trade Restrictions",
    "authorization": "Login",
    "session": "Account Selector",
    "account switching": "Account Selector",
}

RISK_KEYWORDS = [
    "api migration",
    "graphql",
    "rest",
    "account data",
    "trade restrictions",
    "margin",
    "options",
    "authentication",
    "login",
    "money movement",
    "shared component",
    "accessibility",
    "feature flag",
    "rollback",
]

EDGE_CASE_RULES = [
    ("margin account", "Margin account vs cash account"),
    ("cash account", "Margin account vs cash account"),
    ("restricted account", "Restricted vs unrestricted account"),
    ("unrestricted account", "Restricted vs unrestricted account"),
    ("multiple accounts", "Multiple accounts in account selector"),
    ("empty positions", "Empty positions list"),
    ("api failure", "API failure"),
    ("failed response", "API failure"),
    ("delayed api", "Delayed API response"),
    ("slow response", "Delayed API response"),
    ("sorting persistence", "Sorting persistence after app restart"),
    ("voiceover", "VoiceOver accessibility focus"),
    ("screen reader", "VoiceOver accessibility focus"),
    ("feature flag", "Feature flag enabled vs disabled"),
]

CHECKLIST_BASE = [
    "Unit tests updated",
    "API contract verified",
    "Feature flags tested",
    "Accessibility checked",
    "Regression completed",
    "Error states verified",
    "Analytics/logging verified",
    "Rollback plan documented",
]


# Utility helpers

def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", " ", text.lower())


def tokenize(text: str) -> List[str]:
    return [token for token in normalize_text(text).split() if token]


def count_shared_tokens(source: str, target: str) -> int:
    source_tokens = set(tokenize(source))
    target_tokens = set(tokenize(target))
    return len(source_tokens.intersection(target_tokens))


def simple_similarity(source: str, target: str) -> float:
    source_set = set(tokenize(source))
    target_set = set(tokenize(target))
    if not source_set or not target_set:
        return 0.0
    return len(source_set.intersection(target_set)) / len(source_set.union(target_set))


def detect_impacted_modules(text: str) -> List[str]:
    normalized = normalize_text(text)
    impacted = set()
    for keyword, module in KEYWORD_MODULE_MAP.items():
        if keyword in normalized:
            impacted.add(module)
    # Add module inference from direct names
    for module in MODULES:
        if normalize_text(module) in normalized:
            impacted.add(module)
    # Use fallback to Regression Testing whenever there is risk-related language
    if any(keyword in normalized for keyword in ["api", "feature flag", "regression", "accessibility"]):
        impacted.add("Regression Testing")
    return sorted(impacted, key=lambda item: MODULES.index(item) if item in MODULES else len(MODULES))


def calculate_risk_score(text: str, impacted_modules: List[str]) -> Tuple[int, str]:
    normalized = normalize_text(text)
    score = 1
    reasons = []

    for phrase in RISK_KEYWORDS:
        if phrase in normalized:
            score += 1
            reasons.append(f"Detected key risk phrase '{phrase}'.")

    score += max(0, len(impacted_modules) - 2)

    if "api migration" in normalized or "graphql" in normalized or "rest" in normalized:
        score += 1
    if "authentication" in normalized or "login" in normalized:
        score += 1
    if "margin" in normalized or "options" in normalized:
        score += 1
    if "shared component" in normalized or "shared components" in normalized:
        score += 1

    score = min(max(score, 1), 5)
    if not reasons:
        reasons.append("Score is driven by the number of impacted modules and release complexity.")
    if len(impacted_modules) > 3:
        reasons.append("Multiple impacted modules increase the overall regression surface.")

    risk_label = RISK_LABELS[score]
    explanation = " ".join(reasons) + f" Final score is {score} ({risk_label})."
    return score, explanation


def generate_test_cases(text: str, impacted_modules: List[str]) -> List[Dict[str, str]]:
    normalized = normalize_text(text)
    test_cases = []

    module_test_map = {
        "Portfolio": [
            ("Portfolio tab flow", "High", "Functional", "Validate portfolio updates and account navigation."),
            ("Position display after account switch", "Medium", "Regression", "Ensure portfolio values refresh with the selected account."),
        ],
        "Balances": [
            ("Balances API contract", "High", "API", "Verify REST response shape and balance fields."),
            ("Cash vs margin balances", "Medium", "Functional", "Validate balance calculations for cash and margin accounts."),
        ],
        "Positions": [
            ("Sorting persistence", "High", "Regression", "Confirm positions sort order persists after restart."),
            ("Empty positions handling", "Medium", "Edge Case", "Validate empty positions list and placeholder state."),
        ],
        "Account Selector": [
            ("Account switching state", "High", "Functional", "Verify multi-account selection and default persistence."),
            ("Selector accessibility labels", "Medium", "Accessibility", "Ensure account selector fields are announced properly."),
        ],
        "Trade Restrictions": [
            ("Restricted account workflow", "High", "Functional", "Test access controls for restricted vs unrestricted accounts."),
            ("Trading eligibility enforcement", "Medium", "Regression", "Validate that restricted accounts cannot execute prohibited actions."),
        ],
        "Margin": [
            ("Margin account validation", "High", "Functional", "Verify margin-specific rules and account limits."),
            ("Interest and leverage limits", "Medium", "Edge Case", "Test margin-specific edge cases for approval triggers."),
        ],
        "Options": [
            ("Options trade rules", "High", "Functional", "Verify options flow and order restrictions."),
            ("Options visibility", "Low", "Regression", "Ensure options options are visible only when enabled."),
        ],
        "Watchlist": [
            ("Watchlist persistence", "Medium", "Regression", "Verify watchlist state is preserved after app restart."),
            ("Watchlist accessibility", "Low", "Accessibility", "Ensure watchlist items are keyboard and screen reader accessible."),
        ],
        "Login": [
            ("Authentication flow", "High", "Functional", "Validate login and session reauthentication flows."),
            ("Authorization failure handling", "Medium", "API", "Confirm error paths for failed login attempts."),
        ],
        "Accessibility": [
            ("VoiceOver labels", "High", "Accessibility", "Validate screen reader labels and focus order."),
            ("Dynamic type support", "Medium", "Accessibility", "Confirm UI remains readable with large text settings."),
        ],
        "API / Networking": [
            ("API response handling", "High", "API", "Verify API failures and delayed responses are surfaced gracefully."),
            ("Network retry behavior", "Medium", "Regression", "Confirm retry logic and error banners for networking issues."),
        ],
        "Regression Testing": [
            ("Full regression path", "High", "Regression", "Run key regression scenarios across impacted modules."),
            ("Feature flag rollback path", "Medium", "Regression", "Validate rollback and feature-flag toggle behavior."),
        ],
    }

    for module in impacted_modules:
        cases = module_test_map.get(module, [])
        for title, priority, test_type, reason in cases:
            test_cases.append(
                {
                    "Module": module,
                    "Test title": title,
                    "Priority": priority,
                    "Test type": test_type,
                    "Reason": reason,
                }
            )

    if "api migration" in normalized or "graphql" in normalized or "rest" in normalized:
        test_cases.append(
            {
                "Module": "API / Networking",
                "Test title": "API contract migration",
                "Priority": "High",
                "Test type": "API",
                "Reason": "Validate new API contract and fallback behavior for legacy clients.",
            }
        )

    if "feature flag" in normalized:
        test_cases.append(
            {
                "Module": "Regression Testing",
                "Test title": "Feature flag toggle coverage",
                "Priority": "High",
                "Test type": "Regression",
                "Reason": "Verify behavior with feature flag enabled and disabled.",
            }
        )

    if "accessibility" in normalized or "voiceover" in normalized or "screen reader" in normalized:
        test_cases.append(
            {
                "Module": "Accessibility",
                "Test title": "Screen reader validation",
                "Priority": "High",
                "Test type": "Accessibility",
                "Reason": "Confirm assistive technology and focus order support.",
            }
        )

    if len(test_cases) == 0:
        test_cases.append(
            {
                "Module": "General",
                "Test title": "Core regression scenario",
                "Priority": "Medium",
                "Test type": "Regression",
                "Reason": "Run the main end-to-end scenario for the release note." ,
            }
        )

    return test_cases


def detect_edge_cases(text: str, impacted_modules: List[str]) -> List[str]:
    normalized = normalize_text(text)
    edge_cases = set()

    for phrase, case in EDGE_CASE_RULES:
        if phrase in normalized:
            edge_cases.add(case)

    if "account selector" in normalized or "multi-account" in normalized:
        edge_cases.add("Multiple accounts in account selector")
    if "sorting" in normalized or "persistence" in normalized:
        edge_cases.add("Sorting persistence after app restart")
    if "accessibility" in normalized:
        edge_cases.add("VoiceOver accessibility focus")

    for module in impacted_modules:
        if module == "Balances":
            edge_cases.add("API failure")
            edge_cases.add("Money movement reconciliation")
        if module == "Margin":
            edge_cases.add("Margin account vs cash account")
        if module == "Trade Restrictions":
            edge_cases.add("Restricted vs unrestricted account")

    prioritized = sorted(edge_cases)
    return prioritized


def generate_readiness_checklist(text: str, risk_score: int) -> List[Dict[str, str]]:
    checklist = []
    normalized = normalize_text(text)
    for item in CHECKLIST_BASE:
        status = "Recommended"
        if item == "Regression completed" and risk_score >= 4:
            status = "Required"
        if item == "Accessibility checked" and "accessibility" in normalized:
            status = "Required"
        checklist.append({"Item": item, "Status": status})
    return checklist


def retrieve_historical_patterns(text: str) -> List[Dict[str, str]]:
    scored = []
    for pattern in HISTORICAL_PATTERNS:
        similarity = simple_similarity(text, pattern["description"])
        shared = count_shared_tokens(text, pattern["description"])
        score = similarity + shared * 0.05
        scored.append((score, pattern))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [pattern for _, pattern in scored[:3]]


def generate_ai_summary(text: str, impacted_modules: List[str], risk_score: int, risk_explanation: str) -> str:
    summary = (
        f"This release impacts {', '.join(impacted_modules)} with a risk score of {risk_score} ({RISK_LABELS[risk_score]}). "
        f"The risk assessment is based on {risk_explanation.lower()} "
        f"Key focus areas include API/Networking, module regression coverage, and any accessibility or account persistence changes."
    )
    return summary


def generate_markdown_report(result: Dict) -> str:
    lines = [
        f"# AI Release Impact Analyzer Report",
        f"**Generated:** {datetime.utcnow().isoformat()} UTC",
        "",
        "## Release Input",
        result["input_text"],
        "",
        "## Impacted Modules",
        *[f"- {module}" for module in result["impacted_modules"]],
        "",
        f"## Risk Score: {result['risk_score']} ({RISK_LABELS[result['risk_score']]})",
        f"**Explanation:** {result['risk_explanation']}",
        "",
        "## Regression Test Recommendations",
        *[f"- **{test['Module']}**: {test['Test title']} ({test['Priority']}, {test['Test type']}) — {test['Reason']}" for test in result["test_cases"]],
        "",
        "## Edge Cases",
        *[f"- {edge_case}" for edge_case in result["edge_cases"]],
        "",
        "## Readiness Checklist",
        *[f"- [ ] {item['Item']} ({item['Status']})" for item in result["readiness_checklist"]],
        "",
        "## AI Summary",
        result["ai_summary"],
        "",
        "## Similar Historical Patterns",
        *[f"- **{pattern['title']}**: {pattern['description']}" for pattern in result["historical_patterns"]],
    ]
    return "\n".join(lines)


def is_openai_enabled() -> bool:
    return bool(os.getenv("OPENAI_API_KEY")) and openai is not None


def try_openai_summary(text: str) -> str:
    if not is_openai_enabled():
        return ""
    prompt = (
        "Summarize the release description for an engineering review. "
        "Highlight impacted modules, regression risk, and release readiness in a professional tone.\n\n"
        f"Release notes:\n{text}"
    )
    try:
        openai.api_key = os.getenv("OPENAI_API_KEY")
        completion = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.3,
        )
        return completion.choices[0].message.content.strip()
    except Exception:
        return ""


def analyze_release_input(text: str) -> Dict:
    impacted_modules = detect_impacted_modules(text)
    risk_score, risk_explanation = calculate_risk_score(text, impacted_modules)
    test_cases = generate_test_cases(text, impacted_modules)
    edge_cases = detect_edge_cases(text, impacted_modules)
    readiness_checklist = generate_readiness_checklist(text, risk_score)
    historical_patterns = retrieve_historical_patterns(text)
    ai_summary = try_openai_summary(text)
    if not ai_summary:
        ai_summary = generate_ai_summary(text, impacted_modules, risk_score, risk_explanation)

    return {
        "input_text": text,
        "impacted_modules": impacted_modules,
        "risk_score": risk_score,
        "risk_label": RISK_LABELS[risk_score],
        "risk_explanation": risk_explanation,
        "test_cases": test_cases,
        "edge_cases": edge_cases,
        "readiness_checklist": readiness_checklist,
        "historical_patterns": historical_patterns,
        "ai_summary": ai_summary,
    }


def main() -> None:
    st.set_page_config(
        page_title="AI Release Impact Analyzer",
        page_icon="📈",
        layout="wide",
    )

    st.title("AI Release Impact Analyzer")
    st.markdown(
        "Use this tool to analyze release notes, Jira stories, PR summaries, or code-change descriptions for affected modules, risk, regression tests, edge cases, and release readiness."
    )

    with st.sidebar:
        st.header("Project Info")
        st.write(
            "A financial mobile application release impact analyzer inspired by Portfolio, Balances, Positions, Account Selector, Trade Restrictions, Margin, Options, Watchlist, and Accessibility modules."
        )
        st.markdown("#### Sample modules")
        for module in MODULES:
            st.write(f"- {module}")
        if openai is None:
            st.warning("OpenAI package not installed. Install requirements to enable OpenAI summarization.")
        elif not os.getenv("OPENAI_API_KEY"):
            st.warning("OPENAI_API_KEY not set. Add your key to .env or export it before running the app.")
        else:
            st.success("OpenAI support enabled")

    input_text = st.text_area("Release notes / PR summary / Jira story", SAMPLE_INPUT, height=220)
    if st.button("Use sample input"):
        input_text = SAMPLE_INPUT

    if input_text.strip():
        result = analyze_release_input(input_text)

        tabs = st.tabs([
            "Impact Summary",
            "Test Plan",
            "Edge Cases",
            "Readiness Checklist",
            "Historical Patterns",
            "Export",
        ])

        with tabs[0]:
            st.metric("Risk score", f"{result['risk_score']} ({result['risk_label']})")
            st.metric("Impacted module count", len(result["impacted_modules"]))
            st.subheader("Affected Modules")
            if result["impacted_modules"]:
                st.write(", ".join(result["impacted_modules"]))
            else:
                st.write("No explicit module matches detected; review manually.")

            st.subheader("Risk Explanation")
            st.write(result["risk_explanation"])

            with st.expander("AI Summary"):
                st.write(result["ai_summary"])

        with tabs[1]:
            st.subheader("Regression Test Recommendations")
            st.write(
                "Review test cases grouped by module, priority, and type. Use these to coordinate QA and engineering validation."
            )
            if result["test_cases"]:
                st.table(result["test_cases"])
            else:
                st.write("No test cases generated.")

        with tabs[2]:
            st.subheader("Edge Cases to Validate")
            if result["edge_cases"]:
                for item in result["edge_cases"]:
                    st.write(f"- {item}")
            else:
                st.write("No explicit edge cases found; standard regression should still apply.")

        with tabs[3]:
            st.subheader("Release Readiness Checklist")
            for item in result["readiness_checklist"]:
                st.write(f"- **{item['Item']}** — {item['Status']}")

        with tabs[4]:
            st.subheader("Similar Historical Patterns")
            for pattern in result["historical_patterns"]:
                st.markdown(f"**{pattern['title']}**")
                st.write(pattern["description"])
                st.write(f"Modules: {', '.join(pattern['modules'])}")

        with tabs[5]:
            st.subheader("Export Analysis")
            report_md = generate_markdown_report(result)
            st.download_button(
                label="Download Markdown Report",
                data=report_md,
                file_name="release-impact-analysis.md",
                mime="text/markdown",
            )
            st.text_area("Markdown preview", report_md, height=320)
    else:
        st.warning("Paste release notes, PR summary, or Jira description to begin analysis.")


if __name__ == "__main__":
    main()
