
"""Explicit local working-session persistence.

Not an admission interface for fractal memory.
Not exposed through the readonly cognitive consumer.
"""

from pathlib import Path
import json
import os
import tempfile

from .x120_procedural_session_runtime import (
    seal_session,
    restore_session,
)


MAX_FILE_SIZE = 24 * 1024 * 1024


class WorkingSessionStore:

    def __init__(self, directory):

        self.directory = Path(directory).resolve()

        if not self.directory.is_dir():

            raise ValueError(
                "EXPLICIT_SESSION_DIRECTORY_REQUIRED"
            )

    def _path(self, checkpoint_id):

        if (
            not isinstance(checkpoint_id, str)
            or not checkpoint_id.startswith("X120-")
            or len(checkpoint_id) != 29
            or any(
                c not in "0123456789abcdef"
                for c in checkpoint_id[5:]
            )
        ):

            raise ValueError(
                "CHECKPOINT_IDENTIFIER_INVALID"
            )

        target = self.directory / (
            checkpoint_id + ".json"
        )

        if (
            target.is_symlink()
            or target.resolve().parent
                != self.directory
        ):

            raise ValueError(
                "CHECKPOINT_PATH_REDIRECTED"
            )

        return target

    def save(self, snapshot):

        checkpoint = seal_session(snapshot)

        target = self._path(
            checkpoint["checkpoint_id"]
        )

        raw = json.dumps(
            checkpoint,
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
        ).encode("utf-8")

        if len(raw) > MAX_FILE_SIZE:

            raise ValueError(
                "CHECKPOINT_SIZE_LIMIT"
            )

        if target.exists():

            if target.read_bytes() != raw:

                raise ValueError(
                    "CHECKPOINT_CONTENT_COLLISION"
                )

            return checkpoint

        fd, tmp_name = tempfile.mkstemp(
            prefix=".x120-",
            suffix=".tmp",
            dir=self.directory,
        )

        temporary = Path(tmp_name)

        try:

            with os.fdopen(fd, "wb") as stream:

                stream.write(raw)

                stream.flush()

                os.fsync(stream.fileno())

            # No overwrite of an existing checkpoint.

            os.link(temporary, target)

        except FileExistsError:

            if target.read_bytes() != raw:

                raise ValueError(
                    "CONCURRENT_CHECKPOINT_COLLISION"
                )

        finally:

            temporary.unlink(missing_ok=True)

        return checkpoint

    def load(
        self,
        checkpoint_id,
        expected_session_id,
    ):

        target = self._path(checkpoint_id)

        if target.stat().st_size > MAX_FILE_SIZE:

            raise ValueError(
                "CHECKPOINT_SIZE_LIMIT"
            )

        checkpoint = json.loads(
            target.read_bytes()
        )

        if checkpoint.get("checkpoint_id") != checkpoint_id:

            raise ValueError(
                "CHECKPOINT_FILENAME_DIVERGENCE"
            )

        return restore_session(
            checkpoint,
            expected_session_id,
        )

    def save_native_session(self, session):

        from brody.orchestration.session_orchestrator import (
            BrodyDialogueSession,
        )

        from dataclasses import (
            is_dataclass,
            asdict,
        )

        if not isinstance(
            session,
            BrodyDialogueSession,
        ):

            raise TypeError(
                "CANONICAL_SESSION_REQUIRED"
            )

        snapshot = session.get_snapshot()

        if is_dataclass(snapshot):

            snapshot = asdict(snapshot)

        if not isinstance(snapshot, dict):

            raise TypeError(
                "CANONICAL_SNAPSHOT_CONTRACT_UNSUPPORTED"
            )

        return self.save(snapshot)
