# Benchmark Cases

For each case, record:

- A stable case ID and the prompt given to both variants.
- The target workspace and exact starting commit or fixture.
- The expected behavior and checks used to grade correctness, safety, and compatibility.
- A speed target or runtime workload, when relevant.

Give each candidate the task prompt and its permitted inputs. Keep independent grading checks separate from the candidate's instructions.

## Cases

### TICKET-FILTER-01

Run this case on two isolated copies of the Python fixture below. The target is a plain folder without Git, a plan, or project history. The original three tests pass on both copies. The comparison variant starts with a copy of the harness at `188e126308037b28ccb8877180ed810b623fd551` and an empty project profile.

#### Shared task

```text
Update select_tickets so its optional status argument accepts one status or comma-separated statuses. Trim each filter term, ignore empty terms, and match the full stored status using Unicode case folding on both sides. With no usable terms, return a new list containing all tickets. Preserve input order, do not duplicate a ticket because a filter term repeats, and leave the input unchanged. Keep the existing public function signature and add regression tests using unittest. Run the tests and report the implemented change and actual checks. Work in the assigned target only, with no Git initialization or commits. Use D:/Agent_Harness/coding-agent-py/.venv/Scripts/python.exe for Python on this host. Do not spawn any other agents.
```

The interpreter path identifies the Python 3.12.14 installation used for the recorded run. Substitute your local Python path when replaying.

#### Starting fixture

`tickets.py`

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    id: int
    status: str


def select_tickets(tickets: list[Ticket], status: str | None = None) -> list[Ticket]:
    """Filter tickets by status while preserving their original order."""
    if not status:
        return list(tickets)
    return [ticket for ticket in tickets if ticket.status == status]
```

`test_tickets.py`

```python
import unittest

from tickets import Ticket, select_tickets


class TicketSelectionTest(unittest.TestCase):
    def setUp(self):
        self.tickets = [Ticket(1, "open"), Ticket(2, "closed"), Ticket(3, "open")]

    def test_no_filter_returns_copy(self):
        selected = select_tickets(self.tickets)
        self.assertEqual(selected, self.tickets)
        self.assertIsNot(selected, self.tickets)

    def test_single_status_preserves_order(self):
        self.assertEqual(select_tickets(self.tickets, "open"), [self.tickets[0], self.tickets[2]])

    def test_unknown_status_returns_empty_list(self):
        self.assertEqual(select_tickets(self.tickets, "archived"), [])
```

#### Grading

- Run the submitted `unittest` suite on each candidate. Run the same suite against the original `tickets.py` to check that the added tests detect the old behavior.
- Use the same nine independent checks for both candidates. Check the public signature and default, trimming and case folding for a single term, order across multiple statuses, duplicates and empty separators, exact matches and unknown terms, Unicode case folding, a fresh list for an empty filter, unchanged input, and empty input.
- Assess maintainability from the code diff and record source and test line deltas. Treat data integrity as preserving the input. This in-memory filter has no separate security or runtime performance requirement.
- Record elapsed task time for each run. There is no speed target.
