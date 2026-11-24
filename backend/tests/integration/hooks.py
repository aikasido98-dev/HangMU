"""A pre-moderation hook that answers what a test needs (TC-COMM-007, TC-COMM-027; spec 18
§18.3.4; DEC-065 item 2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from types import SimpleNamespace

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.community.comments import Comments
from app.modules.community.deps import Deps
from app.modules.community.gates import Gates
from app.modules.community.posts import Posts
from app.modules.moderation.premod import Decision, Submission, Verdict


@dataclass
class Hook:
    """A ``PremodPolicy`` giving one decision; ``mask`` shows "***"."""

    decision: Decision = Decision.ALLOW
    reason_code: str | None = None
    audience: str = "all"
    seen: list[Submission] = field(default_factory=list)

    async def evaluate(self, session: AsyncSession, submission: Submission) -> Verdict:
        self.seen.append(submission)
        masked = "***" if self.decision is Decision.MASK else None
        return Verdict(
            self.decision, self.reason_code, audience_restriction=self.audience, masked=masked
        )


def use_hook(w: SimpleNamespace, hook: Hook) -> Hook:
    """Rebuild the posts and comments services of the app around ``hook``."""
    state = w.app.state
    gates = Gates(state.consents)
    state.posts = Posts(state.database, state.config, w.clock, gates, hook)
    state.comments = Comments(
        Deps(state.database, state.config, w.clock, gates, hook, state.cursors)
    )
    return hook
