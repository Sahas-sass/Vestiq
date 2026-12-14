from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator

# SQLite returns naive datetimes; label them UTC so browsers show the right local time
UtcDatetime = Annotated[
    datetime, AfterValidator(lambda v: v if v.tzinfo else v.replace(tzinfo=UTC))
]
