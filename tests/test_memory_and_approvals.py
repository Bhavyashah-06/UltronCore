import pytest

from ultron.approvals import ApprovalStore
from ultron.memory import ConversationStore


def test_conversation_persists_messages(tmp_path):
    database = str(tmp_path / "ultron.db")
    store = ConversationStore(database)
    conversation_id = store.add_message(None, "user", "Hello")
    store.add_message(conversation_id, "assistant", "Hi there")
    reopened = ConversationStore(database)
    messages = reopened.get_messages(conversation_id)
    assert [message["content"] for message in messages] == ["Hello", "Hi there"]
    assert [message["role"] for message in messages] == ["user", "assistant"]


def test_approval_is_one_time_and_scoped(tmp_path):
    database = str(tmp_path / "ultron.db")
    store = ApprovalStore(database)
    item = store.create("send_email", "Send the reviewed message to alex@example.com")
    decided = store.decide(item["id"], "approved")
    assert decided["status"] == "approved"
    assert decided["action"] == "send_email"
    with pytest.raises(ValueError, match="already been decided"):
        store.decide(item["id"], "approved")


def test_invalid_approval_decision_is_rejected(tmp_path):
    store = ApprovalStore(str(tmp_path / "ultron.db"))
    item = store.create("open_app", "Open calculator")
    with pytest.raises(ValueError, match="Decision must be"):
        store.decide(item["id"], "maybe")
