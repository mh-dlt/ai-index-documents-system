from langchain_core.tools import BaseTool


class ToolRegistry:

    def __init__(
        self,
        tools: list[BaseTool],
    ):
        self._tools: dict[str, BaseTool] = {}
        for i in tools:
            self._tools[i.name] = i

    def register(
        self,
        tool: BaseTool,
    ) -> None:

        if tool.name in self._tools:
            raise ValueError(
                f"Tool already registered: {tool.name}"
            )

        self._tools[tool.name] = tool

    def get(
        self,
        name: str,
    ) -> BaseTool:

        try:
            return self._tools[name]
        except KeyError:
            raise KeyError(
                f"Unknown tool: {name}"
            )

    def all(self) -> list[BaseTool]:
        return list(self._tools.values())
