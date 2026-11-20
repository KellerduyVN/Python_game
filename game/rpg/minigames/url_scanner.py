"""URL & Homograph Scanner / IAM Session Manager for CD-02."""
from __future__ import annotations

from game.rpg.minigames.iam_session_manager import IamSessionManager

# Re-export IamSessionManager as UrlScanner for backward compatibility
UrlScanner = IamSessionManager
