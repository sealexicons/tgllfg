# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Questions to test with. They have the form that
``tgllfg audit questions`` writes."""

import pytest


@pytest.fixture
def questions() -> dict:
    return {
        "format": 1,
        "questions": [
            {
                "id": "1000000000",
                "text": "Kumain si Ana sa bahay.",
                "before": ["Nasaan si Ana?"],
                "after": [],
                "meaning": [
                    {"id": "aaaaaaa1", "english": "Ana will eat at home."},
                    {"id": "aaaaaaa2", "english": "Ana ate at home."},
                ],
                "goes": {
                    "ask": 'What does "sa bahay" tell you?',
                    "choices": [
                        {"id": "bbbbbbb1", "english": "where she ate"},
                        {"id": "bbbbbbb2", "english": "which Ana it is"},
                    ],
                },
            },
            {
                "id": "2000000000",
                "text": "Sino si Ben?",
                "before": [],
                "after": [],
                "meaning": [
                    {"id": "ccccccc1", "english": "Who is Ben?"},
                    {"id": "ccccccc2", "english": "Where is Ben & <Ana>?"},
                ],
            },
            {
                "id": "3000000000",
                "text": "Umalis na sila.",
                "before": [],
                "after": [],
                "meaning": [
                    {"id": "ddddddd1", "english": "They have left."},
                    {"id": "ddddddd2", "english": "They will leave."},
                ],
            },
        ],
    }
