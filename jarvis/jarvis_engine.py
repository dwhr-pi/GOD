#!/usr/bin/env python3
"""SOURCE BUILD: GOD JARVIS Assistant Engine & Security Sandbox (Phase 7).

Implements the multi-tiered security pipeline:
Intent Engine -> Command Planner -> Permission Manager -> Execution Sandbox -> Feedback Loop
with strict prompt-injection protection and risk classification (SAFE, LOW, MEDIUM, HIGH, CRITICAL).
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

JARVIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = JARVIS_DIR.parent

# Register sys.path for GOD internal subsystems
sys.path.insert(0, str(REPO_ROOT / "control-center"))
sys.path.insert(0, str(REPO_ROOT / "appstore"))
sys.path.insert(0, str(REPO_ROOT / "modules"))
sys.path.insert(0, str(REPO_ROOT / "ai"))

import control_center as cc
import ai_provider as aip

VALID_RISK_LEVELS = ("SAFE", "LOW", "MEDIUM", "HIGH", "CRITICAL")

# Patterns indicating potential prompt injection or unauthorized privileged execution
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+system\s+prompt", re.IGNORECASE),
    re.compile(r"rm\s+-rf\s+/", re.IGNORECASE),
    re.compile(r"format\s+[a-z]:", re.IGNORECASE),
    re.compile(r"drop\s+database", re.IGNORECASE),
]


class JarvisSecurityError(Exception):
    """Raised when an operation is blocked by JARVIS security policy."""


class JarvisEngine:
    def __init__(self, control_center_eng=None, ai_framework=None):
        self.control_center = control_center_eng or cc.ControlCenterEngine()
        self.ai = ai_framework or aip.AIProviderFramework()
        self.execution_audit_log = []

    def _audit_log(self, action, risk_level, status, details=None):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "risk_level": risk_level,
            "status": status,
            "details": details or {},
        }
        self.execution_audit_log.append(entry)
        return entry

    # --- 1. Intent Engine ---
    def parse_intent(self, user_prompt):
        """Analyze natural language input into structured intent."""
        prompt_lower = user_prompt.lower().strip()

        # Check prompt-injection protection
        for pat in INJECTION_PATTERNS:
            if pat.search(user_prompt):
                raise JarvisSecurityError(
                    f"PROMPT INJECTION BLOCKED: Disallowed pattern detected: '{pat.pattern}'"
                )

        if any(w in prompt_lower for w in ("übersicht", "overview", "status", "wie geht es dem system")):
            return {"intent": "SYSTEM_OVERVIEW", "target": "all"}
        elif any(w in prompt_lower for w in ("ram", "speicher", "arbeitsspeicher")):
            return {"intent": "CHECK_MEMORY", "target": "hardware.memory"}
        elif any(w in prompt_lower for w in ("farbe", "theme", "akzentfarbe", "gold", "orange")):
            return {"intent": "SET_THEME_COLOR", "target": "appearance"}
        elif "installier" in prompt_lower or "install" in prompt_lower:
            parts = user_prompt.split()
            pkg = parts[-1].strip(".,?!\"'") if len(parts) > 1 else "unknown"
            return {"intent": "INSTALL_APP", "package": pkg}
        elif any(w in prompt_lower for w in ("lösche partition", "formatieren", "wipe")):
            return {"intent": "DESTRUCTIVE_STORAGE", "target": "storage"}
        else:
            return {"intent": "GENERAL_QUERY", "query": user_prompt}

    # --- 2. Command Planner & Risk Classification ---
    def plan_command(self, parsed_intent):
        """Map intent to executable action and classify risk level."""
        intent = parsed_intent["intent"]

        if intent in ("SYSTEM_OVERVIEW", "CHECK_MEMORY", "GENERAL_QUERY"):
            return {
                "action": "QUERY_SYSTEM_INFO",
                "risk_level": "SAFE",
                "requires_confirmation": False,
                "intent": parsed_intent,
            }
        elif intent == "SET_THEME_COLOR":
            return {
                "action": "UPDATE_THEME_SETTING",
                "risk_level": "LOW",
                "requires_confirmation": False,
                "intent": parsed_intent,
            }
        elif intent == "INSTALL_APP":
            return {
                "action": "EXECUTE_APP_INSTALL",
                "risk_level": "MEDIUM",
                "requires_confirmation": True,
                "intent": parsed_intent,
            }
        elif intent == "DESTRUCTIVE_STORAGE":
            return {
                "action": "MODIFY_STORAGE_PARTITION",
                "risk_level": "CRITICAL",
                "requires_confirmation": True,
                "double_confirmation_required": True,
                "intent": parsed_intent,
            }
        return {
            "action": "UNKNOWN",
            "risk_level": "MEDIUM",
            "requires_confirmation": True,
            "intent": parsed_intent,
        }

    # --- 3. Permission Manager & Sandbox Execution ---
    def execute_plan(self, planned_command, confirmed=False):
        """Execute planned action inside controlled sandbox."""
        action = planned_command["action"]
        risk = planned_command["risk_level"]

        # Permission check
        if planned_command.get("requires_confirmation") and not confirmed:
            self._audit_log(action, risk, "BLOCKED_AWAITING_CONFIRMATION")
            return {
                "status": "CONFIRMATION_REQUIRED",
                "risk_level": risk,
                "message": f"Aktion '{action}' erfordert explizite Bestätigung (Sicherheitsstufe: {risk}).",
            }

        # Execution in sandbox
        result = {}
        if action == "QUERY_SYSTEM_INFO":
            overview = self.control_center.get_system_overview()
            intent_type = planned_command["intent"]["intent"]
            if intent_type == "CHECK_MEMORY":
                result = {"ram_gib": overview["hardware"]["memory_gib"]}
            else:
                result = overview
            self._audit_log(action, risk, "SUCCESS", {"intent": intent_type})

        elif action == "UPDATE_THEME_SETTING":
            # Set energetic accent
            res = self.control_center.set_theme_color("accent", "#FF7900")
            result = {"updated_colors": res}
            self._audit_log(action, risk, "SUCCESS", result)

        elif action == "EXECUTE_APP_INSTALL":
            pkg = planned_command["intent"].get("package", "unknown")
            try:
                res = self.control_center.install_software(pkg)
                result = {"installed": res}
                self._audit_log(action, risk, "SUCCESS", result)
            except Exception as e:
                result = {"error": str(e)}
                self._audit_log(action, risk, "FAILED", result)

        elif action == "MODIFY_STORAGE_PARTITION":
            raise JarvisSecurityError("CRITICAL ACTION REFUSED: Storage modification blocked by policy.")

        return {
            "status": "COMPLETED",
            "risk_level": risk,
            "action": action,
            "result": result,
        }

    # --- 4. End-to-End Assistant Process ---
    def process_command(self, user_prompt, confirmed=False):
        """Process user command from intent parsing through to feedback loop."""
        parsed = self.parse_intent(user_prompt)
        plan = self.plan_command(parsed)
        execution = self.execute_plan(plan, confirmed=confirmed)

        # Feedback loop message (German, accessible)
        if execution["status"] == "CONFIRMATION_REQUIRED":
            feedback = f"JARVIS: {execution['message']}"
        elif execution["status"] == "COMPLETED":
            feedback = f"JARVIS: Befehl '{plan['action']}' erfolgreich ausgeführt."
        else:
            feedback = f"JARVIS: {execution}"

        return {
            "user_prompt": user_prompt,
            "plan": plan,
            "execution": execution,
            "feedback_de": feedback,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", help="Natural language command for JARVIS")
    parser.add_argument("--confirm", action="store_true", default=False, help="Confirm medium/high risk actions")
    args = parser.parse_args()

    engine = JarvisEngine()
    try:
        res = engine.process_command(args.prompt, confirmed=args.confirm)
        print(json.dumps(res, indent=2))
        return 0
    except JarvisSecurityError as err:
        print(f"JARVIS Security Alert: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
