import streamlit as st

def render(stages, current_stage=0):
    lines = []
    for i, stage in enumerate(stages):
        if i == current_stage:
            lines.append(f"  ▶ {stage}  ← active")
        else:
            lines.append(f"    {stage}")
        if i < len(stages) - 1:
            lines.append("    │")
            lines.append("    ▼")
    code = "\n".join(lines)
    st.code(code, language="text")
