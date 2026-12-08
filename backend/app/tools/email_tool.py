from pydantic import BaseModel, Field, ConfigDict


class EmailArgs(BaseModel):

    model_config = ConfigDict(extra="forbid")

    recipient: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        max_length=120
    )

    subject: str = Field(
        min_length=1,
        max_length=150
    )

    body: str = Field(
        min_length=1,
        max_length=2000
    )


def create_email_draft(
    recipient: str,
    subject: str,
    body: str,
    approved: bool = False
) -> dict:

    if approved is not True:

        return {
            "success": False,
            "tool": "email_draft",
            "executed": False,
            "status": "denied",
            "message": (
                "La acción no fue ejecutada "
                "porque requiere aprobación."
            )
        }

    args = EmailArgs(
        recipient=recipient,
        subject=subject,
        body=body
    )

    return {
        "success": True,
        "tool": "email_draft",
        "executed": True,
        "status": "draft_created",
        "simulated": True,
        "sent": False,
        "draft": args.model_dump(),
        "message": (
            "Borrador generado correctamente. "
            "No se ha enviado ningún correo."
        )
    }