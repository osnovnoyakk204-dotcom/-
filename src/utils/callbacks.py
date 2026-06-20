from typing import Tuple

from aiogram.types import CallbackQuery


def parse_callback_params(callback: CallbackQuery, num_trailing: int = 2) -> Tuple[int, ...]:
    """Parse trailing integer parameters from colon-separated callback data.

    Returns a tuple of *num_trailing* ints taken from the end of the data string.
    Raises ValueError on malformed data so callers can respond with an error alert.

    Example:
        parse_callback_params(cb, 2)
        # "admin:verify:approve:12345:0"  ->  (12345, 0)
    """
    parts = callback.data.split(":")
    return tuple(int(parts[-(num_trailing - i)]) for i in range(num_trailing))
