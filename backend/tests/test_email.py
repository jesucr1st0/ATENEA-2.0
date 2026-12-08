from app.tools.email_tool import create_email_draft


def test_denied_email():

    result = create_email_draft(
        recipient="secretaria@horizonte.example",
        subject="Consulta de homologación",
        body="Solicito información sobre homologación.",
        approved=False
    )

    assert result["executed"] is False
    assert result["success"] is False


def test_approved_email():

    result = create_email_draft(
        recipient="secretaria@horizonte.example",
        subject="Consulta de homologación",
        body="Solicito información sobre homologación.",
        approved=True
    )

    assert result["executed"] is True
    assert result["sent"] is False

    assert (
        result["draft"]["subject"]
        == "Consulta de homologación"
    )