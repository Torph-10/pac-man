
class CollectibleManager:
    """Manage regular and super-pacgums in the maze."""

    def __init__(
        self,
        regular_pacgums: list[tuple[int, int]],
        super_pacgums: list[tuple[int, int]]
    ) -> None:
        """Initialize the remaining pacgums."""
        self.regular_pacgums = set(regular_pacgums)
        self.super_pacgums = set(super_pacgums)

    def collect_at(self, x: int, y: int) -> str | None:
        """Collect a pacgum at the given position."""
        position = (x, y)

        if position in self.regular_pacgums:
            self.regular_pacgums.remove(position)
            return "regular"

        if position in self.super_pacgums:
            self.super_pacgums.remove(position)
            return "super"

        return None

    def get_remaining_count(self) -> int:
        """Return the number of remaining pacgums."""
        return (
            len(self.regular_pacgums)
            + len(self.super_pacgums)
        )

    def all_collected(self) -> bool:
        """Check whether all pacgums have been collected."""
        return self.get_remaining_count() == 0
