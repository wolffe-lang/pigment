"""What wolf said when it refused a program, without the warnings around it."""


def errors(text):
    """The parts of wolf's output that are not warnings; all of it if there are none."""
    parts = [x for x in text.split("\n\n") if x.strip()]
    kept = [x for x in parts if not x.lstrip().startswith("warning")]
    return "\n\n".join(kept or parts)[-6000:]
