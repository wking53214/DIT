"""The v13.1 engine as a control.

``legacy/gsa_v13_1_citadel_processor.py`` is preserved as found and imported by
this suite and by nothing else. These tests pin the one defect it repairs and
two that it keeps. They document a historical object; they do not say its
behaviour is correct.
"""

from __future__ import annotations

import asyncio

import pytest

import dit.signing
import gsa_v13_1_citadel_processor as v131
import gsa_v13_citadel_processor as v130

GOOD = "Latency fell 22% because the cache was resized."


async def _good(prompt):
    return GOOD


def _run_twice(module):
    engine = module.CitadelProcessor(generator_fn=_good)

    async def go():
        return [await engine.run("first"), await engine.run("second")]

    return asyncio.run(go())


def test_v13_0_rejects_an_answer_seen_in_an_earlier_run():
    with pytest.raises(SystemError):
        _run_twice(v130)


def test_v13_1_keeps_loop_memory_per_run():
    results = _run_twice(v131)
    assert [r["status"] for r in results] == ["PASS", "PASS"]
    assert [r["attempts"] for r in results] == [1, 1]


def test_v13_1_still_stops_a_loop_inside_one_run():
    prompts = []

    async def hedged(prompt):
        prompts.append(prompt)
        return "It might fall 22%."

    with pytest.raises(SystemError):
        asyncio.run(v131.CitadelProcessor(generator_fn=hedged).run("go"))
    assert len(prompts) == 5
    assert "Generative loop iteration pattern triggered." in prompts[2]


def test_v13_1_still_carries_the_published_key():
    engine = v131.CitadelProcessor(generator_fn=_good)
    assert engine._secret_key == dit.signing.COMPROMISED_V13_KEY


def test_v13_1_gates_and_rules_match_v13_0():
    assert {k: (p.pattern, p.flags) for k, p in v131.GSA_REGEX.items()} == {
        k: (p.pattern, p.flags) for k, p in v130.GSA_REGEX.items()
    }
