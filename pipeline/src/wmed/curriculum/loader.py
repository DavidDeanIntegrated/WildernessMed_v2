"""Load and cross-validate curriculum, source registry, and machine state."""

from __future__ import annotations

from collections.abc import Mapping
from contextlib import contextmanager
from pathlib import Path

from pydantic import BaseModel, Field

from wmed.ioutil import atomic_write_yaml, read_yaml
from wmed.models.organization import IssuingOrganization
from wmed.models.source import Source
from wmed.models.topic import Topic, TopicState
from wmed.paths import RepoPaths


class CurriculumError(ValueError):
    pass


class Curriculum(BaseModel):
    topics: dict[str, Topic]
    domains: dict[str, str] = Field(default_factory=dict)  # id -> display name
    sources: dict[str, Source] = Field(default_factory=dict)
    states: dict[str, TopicState] = Field(default_factory=dict)
    #: Who issues what, and which hostnames are theirs. Empty when the registry
    #: file is absent, which makes official-asset discovery a no-op rather than
    #: a guess.
    organizations: dict[str, IssuingOrganization] = Field(default_factory=dict)

    def state_of(self, topic_id: str) -> TopicState:
        return self.states.get(topic_id, TopicState())


def load_curriculum(paths: RepoPaths) -> Curriculum:
    raw_topics = read_yaml(paths.topics_file) or []
    if not isinstance(raw_topics, list):
        raise CurriculumError("topics.yaml must be a list of topics")
    topics: dict[str, Topic] = {}
    for entry in raw_topics:
        topic = Topic.model_validate(entry)
        if topic.id in topics:
            raise CurriculumError(f"duplicate topic id: {topic.id}")
        topics[topic.id] = topic

    raw_domains = read_yaml(paths.domains_file) or {}
    domains = {str(k): str(v) for k, v in raw_domains.items()}

    raw_registry = read_yaml(paths.source_registry_file) or {}
    sources: dict[str, Source] = {}
    for entry in raw_registry.get("sources", []):
        source = Source.model_validate(entry)
        if source.id in sources:
            raise CurriculumError(f"duplicate source id: {source.id}")
        sources[source.id] = source

    # Optional: a repository without the file simply knows no issuers, and
    # official-asset discovery then has nothing to act on rather than guessing.
    organizations: dict[str, IssuingOrganization] = {}
    if paths.organizations_file.is_file():
        raw_orgs = read_yaml(paths.organizations_file) or {}
        for entry in raw_orgs.get("organizations", []):
            org = IssuingOrganization.model_validate(entry)
            if org.id in organizations:
                raise CurriculumError(f"duplicate organization id: {org.id}")
            organizations[org.id] = org

    states: dict[str, TopicState] = {}
    if paths.topic_state_file.is_file():
        raw_states = read_yaml(paths.topic_state_file) or {}
        states = {tid: TopicState.model_validate(s) for tid, s in raw_states.items()}

    return Curriculum(
        topics=topics,
        domains=domains,
        sources=sources,
        states=states,
        organizations=organizations,
    )


#: How long a state commit waits for another process's commit to finish. A
#: commit holds the lock only for read-check-write, never across provider
#: calls, so a long wait means a stuck holder and is reported, not hidden.
STATE_LOCK_TIMEOUT_S = 30.0


class StateConflict(RuntimeError):
    """A topic's on-disk state is not what the caller's change was based on.

    Nothing was written. The caller's completed work (records, artifacts) stays
    where it is; only its adoption into the lifecycle state was refused."""

    def __init__(self, topic_id: str, expected: TopicState, actual: TopicState) -> None:
        super().__init__(
            f"topic state conflict for {topic_id}: this command started from "
            f"{expected.status.value}, but the state file now says {actual.status.value}"
            + ("" if expected.status is not actual.status else " with different metadata")
            + "; another process changed it meanwhile. Nothing was written to "
            "state/topics-state.yaml; inspect `wmed status` and re-run the command."
        )
        self.topic_id = topic_id
        self.expected = expected
        self.actual = actual


class StateFileUnreadable(RuntimeError):
    """The existing state file cannot be read as topic state. It is never
    replaced by a default or partial state."""


def _states_payload(states: dict[str, TopicState]) -> dict:
    return {tid: s.model_dump(mode="json", exclude_none=True) for tid, s in sorted(states.items())}


def _read_states_strict(paths: RepoPaths) -> dict[str, TopicState]:
    """The committed state, or a refusal. Absent file = no state yet; an
    existing file that is empty, unparseable or not a mapping is damage, and a
    commit built on top of it would erase every other topic."""
    f = paths.topic_state_file
    if not f.exists():
        return {}
    try:
        raw = read_yaml(f)
    except Exception as exc:  # any read or parse failure is the same refusal
        raise StateFileUnreadable(
            f"{f} is not readable topic state ({type(exc).__name__}: {exc}); nothing was written"
        ) from exc
    if not isinstance(raw, dict):
        raise StateFileUnreadable(
            f"{f} does not hold a topic-state mapping (found {type(raw).__name__}); nothing was written"
        )
    try:
        return {str(tid): TopicState.model_validate(s) for tid, s in raw.items()}
    except Exception as exc:
        raise StateFileUnreadable(
            f"{f} holds an invalid topic state ({type(exc).__name__}); nothing was written"
        ) from exc


def state_lock_path(paths: RepoPaths) -> Path:
    """The stable sibling lock file. Never the YAML itself: an atomic replace
    swaps that inode, so a lock on it would protect nothing. Resolved, so two
    spellings (relative path, symlinked root) of one data root share it."""
    target = paths.topic_state_file.resolve()
    return target.with_name("." + target.name + ".lock")


#: Lock paths held by THIS process. flock on a second descriptor of the same
#: file blocks its own holder, so nesting is refused instead of deadlocking.
_HELD_STATE_LOCKS: set[str] = set()


@contextmanager
def _state_lock(paths: RepoPaths, *, timeout: float | None = None):
    import fcntl
    import os
    import time

    lock = state_lock_path(paths)
    key = str(lock)
    if key in _HELD_STATE_LOCKS:
        raise RuntimeError(f"nested topic-state commit on {lock} in one process; nothing was written")
    wait = STATE_LOCK_TIMEOUT_S if timeout is None else timeout
    lock.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o600)
    deadline = time.monotonic() + wait
    try:
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise RuntimeError(
                        f"another process holds the topic-state lock {lock} (waited {wait:.0f}s); "
                        "nothing was written"
                    ) from None
                time.sleep(0.02)
        _HELD_STATE_LOCKS.add(key)
        try:
            yield
        finally:
            _HELD_STATE_LOCKS.discard(key)
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def commit_topic_states(
    paths: RepoPaths,
    changes: Mapping[str, tuple[TopicState, TopicState]],
    *,
    timeout: float | None = None,
) -> dict[str, TopicState]:
    """Commit lifecycle changes for the named topics only, or refuse.

    `changes` maps topic id -> (expected prior state, new state). Under the
    shared-state lock the CURRENT file is read; every named topic must still
    equal its expected state (an absent topic equals the default `TopicState()`),
    or `StateConflict` is raised and nothing is written. Every topic not named
    is preserved exactly as it is on disk now, whatever the caller loaded
    earlier. Returns the committed state of the whole file.
    """
    from wmed.safety import require_operational_write_allowed

    require_operational_write_allowed(paths.topic_state_file, what="topic state")
    with _state_lock(paths, timeout=timeout):
        current = _read_states_strict(paths)
        for tid, (expected, _new) in changes.items():
            actual = current.get(tid, TopicState())
            if actual != expected:
                raise StateConflict(tid, expected, actual)
        updated = dict(current)
        for tid, (_expected, new) in changes.items():
            updated[tid] = new
        if updated != current:
            atomic_write_yaml(paths.topic_state_file, _states_payload(updated))
        return updated


def commit_topic_state(
    paths: RepoPaths, topic_id: str, new_state: TopicState, *, expected: TopicState,
    timeout: float | None = None,
) -> TopicState:
    """`commit_topic_states` for one topic; returns its committed state."""
    return commit_topic_states(paths, {topic_id: (expected, new_state)}, timeout=timeout)[topic_id]


def save_states(paths: RepoPaths, states: dict[str, TopicState]) -> None:
    """INITIALIZE a state file that does not exist yet.

    Replacing an existing file from a caller's dictionary is how a stale
    in-memory copy erased other topics' progress, so it is refused: runtime
    changes go through `commit_topic_state(s)`."""
    from wmed.safety import require_operational_write_allowed

    require_operational_write_allowed(paths.topic_state_file, what="topic state")
    with _state_lock(paths):
        if paths.topic_state_file.exists():
            raise RuntimeError(
                f"{paths.topic_state_file} already exists; save_states only initializes a new state "
                "file. Use commit_topic_state(s) to change topics; nothing was written"
            )
        atomic_write_yaml(paths.topic_state_file, _states_payload(states))


def validate_curriculum(cur: Curriculum) -> list[str]:
    """Return a list of problems; empty list means valid."""
    problems: list[str] = []
    for topic in cur.topics.values():
        if cur.domains and topic.domain not in cur.domains:
            problems.append(f"{topic.id}: unknown domain '{topic.domain}'")
        for ref in topic.prerequisites:
            if ref == topic.id:
                problems.append(f"{topic.id}: is its own prerequisite")
            elif ref not in cur.topics:
                problems.append(f"{topic.id}: unknown prerequisite '{ref}'")
        for ref in topic.related:
            if ref not in cur.topics:
                problems.append(f"{topic.id}: unknown related topic '{ref}'")
        for ref in topic.expected_sources:
            if ref not in cur.sources:
                problems.append(f"{topic.id}: unknown expected source '{ref}'")
    for source in cur.sources.values():
        for ref in source.topics:
            if ref not in cur.topics:
                problems.append(f"source {source.id}: unknown topic '{ref}'")
        for rel in (source.supersedes, source.superseded_by):
            if rel is not None and rel not in cur.sources:
                problems.append(f"source {source.id}: unknown source reference '{rel}'")
    for tid in cur.states:
        if tid not in cur.topics:
            problems.append(f"state file references unknown topic '{tid}'")
    problems.extend(_find_cycles(cur))
    return problems


def _find_cycles(cur: Curriculum) -> list[str]:
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {tid: WHITE for tid in cur.topics}
    problems: list[str] = []

    def visit(tid: str, stack: list[str]) -> None:
        color[tid] = GRAY
        stack.append(tid)
        for pre in cur.topics[tid].prerequisites:
            if pre not in cur.topics:
                continue  # reported separately
            if color[pre] == GRAY:
                cycle = stack[stack.index(pre):] + [pre]
                problems.append("prerequisite cycle: " + " -> ".join(cycle))
            elif color[pre] == WHITE:
                visit(pre, stack)
        stack.pop()
        color[tid] = BLACK

    for tid in cur.topics:
        if color[tid] == WHITE:
            visit(tid, [])
    return problems
