#!/usr/bin/env python3
"""Fail closed when the first-party release provenance policy drifts."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ATTESTATION_ACTION = "actions/attest-build-provenance@v4"
SUBJECT = "crates/${{ inputs.game }}/build/${{ inputs.game }}.tcade"


def check(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    failures: list[str] = []

    if "\npermissions: {}\n" not in text:
        failures.append("workflow-level permissions must default to none")

    permission_match = re.search(
        r"(?m)^    permissions:\n((?:^      [a-z-]+: [^\n]+\n)+)", text
    )
    permissions: dict[str, str] = {}
    if permission_match:
        for line in permission_match.group(1).splitlines():
            key, value = line.strip().split(":", 1)
            permissions[key] = value.strip().split(" #", 1)[0]
    expected_permissions = {
        "attestations": "write",
        "contents": "write",
        "id-token": "write",
    }
    if permissions != expected_permissions:
        failures.append(
            f"release job permissions must be exactly {expected_permissions}, got {permissions}"
        )

    external_actions = re.findall(r"(?m)^\s*(?:- )?uses: ([^\s@]+)@([^\s]+)", text)
    for action, revision in external_actions:
        github_owned = action.startswith(("actions/", "github/"))
        if not re.fullmatch(r"v[0-9]+" if github_owned else r"[0-9a-f]{40}", revision):
            failures.append(f"{action} must use a reviewed GitHub major tag or a third-party commit SHA")

    attestation_use = (
        "uses: " + ATTESTATION_ACTION
    )
    if text.count(attestation_use) != 1:
        failures.append("attestation action must occur once at the approved v4 major")

    subject_line = f"          subject-path: {SUBJECT}"
    if text.count(subject_line) != 1:
        failures.append(f"attestation subject must be exactly {SUBJECT}")

    # Check the operations themselves: display labels and YAML quoting are
    # presentation, not the release security contract.
    ordered_steps = [
        'bash scripts/build.sh "$GAME"',
        attestation_use,
        'gh attestation verify "crates/$GAME/build/$GAME.tcade"',
        'gh release create "$TAG"',
        ".artifacts/termcade-tool/termcade publish",
    ]
    positions = [text.find(step) for step in ordered_steps]
    if (any(text.count(step) != 1 for step in ordered_steps)
            or positions != sorted(positions) or len(set(positions)) != len(positions)):
        failures.append("release steps must remain build, attest, verify, release, publish")

    required_fragments = [
        '            THIRD_PARTY_NOTICES.txt \\',
        'sha256sum "crates/$GAME/build/$GAME.tcade" | tee "crates/$GAME/build/$GAME.tcade.sha256"',
        '"crates/$GAME/build/$GAME.tcade.sha256" \\',
        '--signer-workflow "$GITHUB_REPOSITORY/.github/workflows/release.yml"',
        "--source-ref refs/heads/main",
        '--source-digest "$GITHUB_SHA"',
        '--signer-digest "$GITHUB_SHA"',
        "--deny-self-hosted-runners",
        "--predicate-type https://slsa.dev/provenance/v1",
        'if [ -z "${TERMCADE_TOKEN:-}" ]; then',
        "exit 1",
        "TERMCADE_TOKEN: ${{ secrets.TERMCADE_API_KEY }}",
        ".artifacts/termcade-tool/termcade publish",
    ]
    for fragment in required_fragments:
        if fragment not in text:
            failures.append(f"required release control is missing: {fragment}")

    return failures


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {Path(sys.argv[0]).name} RELEASE_WORKFLOW", file=sys.stderr)
        return 2

    failures = check(Path(sys.argv[1]))
    if failures:
        print("release workflow policy failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1

    print("release workflow policy passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
