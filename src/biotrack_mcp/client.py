
import argparse
import asyncio
import json
import os
import sys

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# ==========================================
# Command-line argument parser
# ==========================================

def build_parser():

    parser = argparse.ArgumentParser(
        prog="biotrack",
        description="BioTrack Biomedical MCP Toolkit"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Tool discovery

    commands.add_parser(
        "tools",
        help="List available MCP tools"
    )

    # Dilution calculator

    dilution = commands.add_parser(
        "dilution",
        help="Calculate stock and diluent volumes"
    )

    dilution.add_argument(
        "stock_concentration", type=float
    )
    dilution.add_argument(
        "target_concentration", type=float
    )
    dilution.add_argument(
        "final_volume_ml", type=float
    )

    # Register a sample

    register = commands.add_parser(
        "register",
        help="Register a sample from a JSON file"
    )

    register.add_argument("file", type=Path)

    # Retrieve a sample

    get = commands.add_parser(
        "get",
        help="Retrieve a sample by ID"
    )

    get.add_argument("sample_id")

    # List and filter samples

    listing = commands.add_parser(
        "list",
        help="List registered samples"
    )

    listing.add_argument("--project")
    listing.add_argument("--sample-type")
    listing.add_argument("--status")

    # Update sample status

    update = commands.add_parser(
        "update",
        help="Update a sample's status"
    )

    update.add_argument("sample_id")
    update.add_argument(
        "status",
        choices=[
            "Collected",
            "Stored",
            "Processing",
            "Processed",
            "Discarded"
        ]
    )

    # Protein mass

    mass = commands.add_parser(
        "mass",
        help="Calculate total protein mass"
    )

    mass.add_argument("sample_id")

    # Recovery, concentration and comparison

    for name, description in [
        ("recovery", "Calculate protein recovery"),
        ("fold", "Calculate fold concentration"),
        ("compare", "Compare two samples")
    ]:

        subparser = commands.add_parser(
            name,
            help=description
        )

        subparser.add_argument("initial_sample_id")
        subparser.add_argument("final_sample_id")

    # Molarity calculator

    molarity = commands.add_parser(
        "molarity",
        help="Calculate solution molarity"
    )

    molarity.add_argument("mass_g", type=float)

    molarity.add_argument(
        "molecular_weight_g_mol", type=float
    )

    molarity.add_argument("volume_l", type=float)

    # Project summary

    summary = commands.add_parser(
        "summary",
        help="Summarize a biomedical project"
    )

    summary.add_argument("project")

    return parser


# ==========================================
# Map CLI commands to MCP tools
# ==========================================

TOOL_MAP = {
    "dilution": "calculate_dilution",
    "register": "register_sample",
    "get": "get_sample",
    "list": "list_samples",
    "update": "update_status",
    "mass": "calculate_protein_mass",
    "recovery": "calculate_protein_recovery",
    "fold": "calculate_fold_concentration",
    "molarity": "calculate_molarity",
    "compare": "compare_samples",
    "summary": "summarize_project"
}


def build_arguments(args):

    arguments = vars(args).copy()

    arguments.pop("command")

    if args.command == "register":

        sample_data = json.loads(
            args.file.read_text(encoding="utf-8")
        )

        return {"sample": sample_data}

    return {
        key: value
        for key, value in arguments.items()
        if value is not None
    }


# ==========================================
# MCP client communication
# ==========================================

async def run_client(args):

    arguments = (
        {}
        if args.command == "tools"
        else build_arguments(args)
    )

    db_path = os.environ.get("BIOTRACK_DB_PATH")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "biotrack_mcp.server"],
        env=(
            {"BIOTRACK_DB_PATH": db_path}
            if db_path is not None
            else None
        )
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover available tools

            if args.command == "tools":

                tools = await session.list_tools()

                print("Available BioTrack MCP tools:\n")

                for tool in tools.tools:
                    print(f"- {tool.name}")

                return 0

            # Execute the requested MCP tool

            tool_name = TOOL_MAP[args.command]

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            if result.isError:

                for content in result.content:
                    print(
                        getattr(content, "text", str(content)),
                        file=sys.stderr
                    )

                return 1

            # Display structured results

            if result.structuredContent is not None:

                print(json.dumps(
                    result.structuredContent,
                    indent=4
                ))

            else:

                for content in result.content:
                    print(
                        getattr(content, "text", str(content))
                    )

            return 0


# ==========================================
# Client entry point
# ==========================================

def main():

    parser = build_parser()

    args = parser.parse_args()

    try:

        return asyncio.run(run_client(args))

    except (ValueError, OSError, RuntimeError) as error:

        print(f"Error: {error}", file=sys.stderr)

        return 1

    except KeyboardInterrupt:

        print("\nOperation cancelled.", file=sys.stderr)

        return 130


if __name__ == "__main__":
    raise SystemExit(main())
