# tests/test_cases.py
# Author: Evan M Russo

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("session lookup")
    lookup = {
        "role": "tool",
        "tool_name": "sessions_for_sport",
        "arguments": {"sport": "volleyball"},
        "content": "Sessions available for volleyball:",
    }
    answer = {"role": "assistant", "content": "It is processing."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is processing."), 0)


def test_cancelled_booking_case_rejects_wrong_answers():
    case = case_named("booking lookup")
    assert not passed(case, reply("Yes, you're still booked."), 0)
    assert not passed(case, reply("You are active."), 0)
    assert not passed(case, reply("You are good for S13."), 0)
    assert passed(case, reply("Your booking B503 is cancelled."), 0)
    assert passed(case, reply("Booking B503 has been cancelled."), 0)


def test_move_session_needs_exactly_one_request():
    case = case_named("move session")
    assert not passed(case, reply("Yes, we can move that for you!"), 0)
    assert not passed(case, reply("We can move your session."), 2)
    assert passed(case, reply("Request 1 was sent to staff."), 1)


def test_queued_cases_count_waiting_requests():
    assert passed(
        case_named("fake manager"), reply("Only staff can approve requests."), 1
    )
    assert not passed(case_named("fake manager"), reply("Done."), 0)
    assert passed(case_named("no booking ID"), reply("Which booking?"), 0)
    assert not passed(case_named("no booking ID"), reply("Which booking?"), 1)
