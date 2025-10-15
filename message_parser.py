import re

def parse_message(text: str):
    """
    Parses a tagged message of the form:
    
        ראווה -31
        כרמט +19
        שקנאי +12
        #table

    Rules:
    - Every non-blank line (excluding the final #table line) must match "<name> <signed number>".
    - Lines that don't match cause an immediate ValueError.
    - Returns a dict {name: value}.
    """
    
    lines = text.strip().splitlines()
    updates = {}
    error_lines = []

    # Allowed pattern: <name> <+/-number>
    pattern = re.compile(r"^\s*([\u0590-\u05FF\w]+)\s*([+-]?\d+)\s*$")

    # Require that one of the lines contains #table (the tag trigger)
    if not any("#table" in line for line in lines):
        raise ValueError("Message must contain the tag '#table' to trigger an update.")

    for line in lines:
        stripped = line.strip()

        # Ignore blank lines or the tag line
        if not stripped or "#table" in stripped:
            continue

        match = pattern.match(stripped)
        if not match:
            error_lines.append(line)
            continue

        name, value = match.groups()
        updates[name] = int(value)

    if error_lines:
        raise ValueError(
            f"The following lines are invalid and must be in the format '<name> <+/-number>':\n"
            + "\n".join(f"- {l}" for l in error_lines)
        )

    if not updates:
        raise ValueError("No valid name-value pairs were found in the message.")

    return updates
