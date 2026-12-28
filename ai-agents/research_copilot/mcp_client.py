import asyncio
import json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_URL = "http://127.0.0.1:8001/mcp"


async def discover_tools():

    async with streamablehttp_client(MCP_URL) as (
        read_stream,
        write_stream,
        _
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            result = await session.list_tools()

            for tool in result.tools:
                print(tool.name)

async def execute_tool(
    tool_name: str,
    arguments: dict
):

    async with streamablehttp_client(MCP_URL) as (
        read_stream,
        write_stream,
        _
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            if result.isError:
                raise RuntimeError(str(result.content))

            if result.structuredContent is not None:
                return result.structuredContent

            return json.loads(result.content[0].text)
if __name__ == "__main__":

    result = asyncio.run(
        execute_tool(
            "predict",
            {
                "model_id": "mdl_28fb62fb",
                "rows": [
                    {
                        "age": 50,
                        "sex": 1,
                        "bmi": 28.5,
                        "bp": 95,
                        "s1": 180,
                        "s2": 100,
                        "s3": 55,
                        "s4": 3.5,
                        "s5": 4.5,
                        "s6": 90
                    }
                ]
            }
        )
    )

    print(json.dumps(result, indent=4))