"""A generator that never answers must fail the run, not hang it."""

import asyncio

import pytest

from dit import FAST, DeterministicIntegrityTower, GeneratorTimeout

COMPLIANT = "Throughput rose because the cache was enabled."


def tower(generator, **changes):
    return DeterministicIntegrityTower(generator, config=FAST.with_(**changes))


async def hang(prompt):
    await asyncio.sleep(3600)


def test_a_hanging_generator_raises():
    run = tower(hang, generator_timeout_seconds=0.05).run("status")
    # The outer limit only matters if the inner one is broken: fail, do not hang.
    with pytest.raises(GeneratorTimeout):
        asyncio.run(asyncio.wait_for(run, 5))


def test_a_generator_that_ignores_cancellation_still_times_out():
    async def stubborn(prompt):
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            await asyncio.sleep(0.5)
        return COMPLIANT

    async def timed():
        loop = asyncio.get_running_loop()
        started = loop.time()
        with pytest.raises(GeneratorTimeout):
            await tower(stubborn, generator_timeout_seconds=0.05).run("status")
        return loop.time() - started

    assert asyncio.run(timed()) < 0.4


def test_the_generators_own_timeout_error_is_not_relabelled():
    async def fails(prompt):
        raise TimeoutError("upstream")

    with pytest.raises(TimeoutError) as caught:
        asyncio.run(tower(fails).run("status"))
    assert not isinstance(caught.value, GeneratorTimeout)


def test_cancelling_the_run_cancels_the_generator():
    cancelled = []

    async def generator(prompt):
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            cancelled.append(True)
            raise

    async def main():
        run = asyncio.create_task(tower(generator).run("status"))
        await asyncio.sleep(0.05)
        run.cancel()
        with pytest.raises(asyncio.CancelledError):
            await run
        await asyncio.sleep(0)

    asyncio.run(main())
    assert cancelled == [True]


def test_the_default_limit_is_on_and_bad_values_are_refused():
    assert FAST.generator_timeout_seconds == 120.0
    assert FAST.with_(generator_timeout_seconds=None).generator_timeout_seconds is None
    for bad in (0, -1, float("nan")):
        with pytest.raises(ValueError):
            FAST.with_(generator_timeout_seconds=bad)
