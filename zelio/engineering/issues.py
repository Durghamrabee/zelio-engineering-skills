"""Shared diagnostic representation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    path: str
    message: str


class Findings(list):
    def add(self, severity, code, path, message):
        self.append(Issue(severity, code, path, message))

    @property
    def valid(self):
        return all(issue.severity != "error" for issue in self)
