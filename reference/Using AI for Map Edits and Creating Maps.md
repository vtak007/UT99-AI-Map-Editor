
 
Practical Workarounds for AI-Assisted UT99 Mapping

While you cannot plug an MCP server directly into UnrealEd 2, you can still use AI agents to build or edit UT99 maps through text-based formats and modern open-source tools:

- **T3D Text File Generation.** UnrealEd 2 imports and exports map geometry, brushes, lights, and actor placements as plain-text `.t3d` (Unreal Text) files. You can use a standard **Filesystem MCP server** to let an AI agent read, write, and modify `.t3d` brush and actor definitions directly on your drive, which you can then import into UnrealEd via **File > Import**.


Would you like help setting up a **T3D generation workflow** with an AI coding assistant:?


==🟡I have two uses for agents or a mapping skill. I have a map that someone didnt complete and i have maps that are generating different types of errors.==

For both finishing an incomplete map and debugging map errors in UT99, **combining a Filesystem MCP server with UnrealEd 2's `.t3d` export/import feature and command-line utilities (`ucc.exe`)** is the best setup. Because `.t3d` files are plain text, an AI agent can read your entire level structure, find broken logic or BSP flaws, and write fixes directly to disk.

1. Fixing Map Errors via T3D & Log Analysis

An AI agent with file access can audit a broken map much faster than manual inspection in UnrealEd:

- **BSP Holes & Non-Coplanar Polygons:** Export the map to `.t3d` (**File > Export**) and let the agent scan brush vertices for floating-point drift, non-coplanar faces, or off-grid coordinates, then snap them cleanly to power-of-two grid units.
- **Broken Actor Links & Triggers:** Have the agent parse all `Begin Actor` blocks to cross-reference `Event` and `Tag` properties, flagging orphaned `Dispatcher`s, broken `Teleporter` URLs, or missing `PathNode` chains.
- **Compile & Build Log Debugging:** Run `ucc.exe` or copy the UnrealEd build log into a text file so the agent can read exact error messages (like missing textures, sound packages, or `ReachSpecs` failures) and pinpoint the offending actors in the `.t3d` file.

2. Completing an Unfinished Map

When picking up someone else's abandoned `.unr` file, an agent can handle the tedious structural and gameplay passes:

- **Map Inventory & Layout Audit:** Export the map to `.t3d` and ask the agent to summarize what is already built—listing room bounds, existing weapon/item pickups, player starts, and unfinished zones.
- **Automated Item & Bot Pathing:** Once you block out or identify empty rooms, the agent can generate properly spaced `PathNode`, `PlayerStart`, `InventorySpot`, and weapon pickup actor blocks in `.t3d` format for you to import.
- **Batch Lighting & Ambient Passes:** The agent can audit dark areas by checking `Light` actor coordinates against room geometry and generate balanced light actors with matching hue/radius settings.

Recommended Setup

1. **Install a Filesystem MCP Server:** Use the official `@modelcontextprotocol/server-filesystem` pointed at your `UnrealTournament/Maps` and export working folders.
2. **Keep Backups:** Always export to a separate `.t3d` file (e.g., `MapName_WIP.t3d`) and import into a fresh UnrealEd session (`File > Import`) rather than overwriting your original `.unr` file directly.

To help you get started, tell me:

- The **specific error messages** you're seeing (BSP holes, compile crashes, bot pathing, etc.)

==🟡I wish to use Claude Code  with the agent or skill==

**==**Claude Code already has built-in tools to read, search, edit, and run terminal commands on your local files.**==**

However, if you want to give Claude Code specialized UT99 mapping abilities—like parsing `.t3d` brush geometry, snapping off-grid vertices, or triggering `ucc.exe` builds—you can either use a **custom `CLAUDE.md` project guide** (fastest) or wrap a **lightweight Python MCP server** around it.

Option 1: Zero-Setup Workflow with `CLAUDE.md` (Recommended)

Because Claude Code operates directly inside your project directory, you can give it domain expertise without running any MCP servers:

1. **Create a Workspace Folder:** Make a folder (e.g., `C:\UT99_AI_Workspace`) and copy your exported `.t3d` maps and UnrealEd error logs into it.
2. **Add a `CLAUDE.md` File:** Place a `CLAUDE.md` file in that folder containing UT99 `.t3d` syntax rules (e.g., `Begin Map`, `Begin Actor Class=Brush`, `CsgOper=CSG_Add/CSG_Subtract`, grid-snapping rules to powers of 2, and `Event`/`Tag` linking rules).
3. **Run Claude Code:** Open your terminal in that folder, run `claude`, and ask it to audit your `.t3d` file for broken triggers, floating-point vertex drift, or missing bot paths.

Option 2: Build a Custom UT99 `.t3d` MCP Server (Python)

If you want reusable, deterministic tools (so Claude doesn't have to manually do math on thousands of brush vertices), you can register a local Python MCP server using `FastMCP`:

- **Useful MCP Tools to Include:**
    - `snap_vertices_to_grid(file_path, grid_size)`: Automatically rounds drifting `Vertex` coordinates in `.t3d` brushes to clean integers.
    - `audit_events_and_tags(file_path)`: Parses all actors and outputs a report of mismatched triggers, movers, and teleporters.
    - `check_missing_assets(file_path, ut99_dir)`: Cross-references `Texture=`, `Sound=`, and `Mesh=` lines against your actual `Textures/`, `Sounds/`, and `System/` folders to catch missing package errors before opening UnrealEd.
- **Register with Claude Code:** Run `claude mcp add ut99-mapper -- python path/to/ut99_mcp.py` in your terminal to connect it.

Quick Tips for the Claude Code + UnrealEd Loop

- **Keep Backups:** Always have Claude write fixes to a new file (e.g., `DM-MapName_fixed.t3d`) so you never lose working geometry.
- **Import Cleanly:** In UnrealEd 2, open a blank map (**File > New**), import the modified `.t3d` (**File > Import**), and run **Build All** to verify the fixes.

Would you like me to generate:

==🟡A ready-to-use **`CLAUDE.md` instruction file** tailored to UT99 `.t3d` syntax and error debugging?The **starter Python script** for a custom `FastMCP` server with vertex-snapping and trigger-auditing tools?==

Here are both files ready to drop into your working folder.

1. Project Folder Setup

Create a workspace folder (for example, `C:\UT99_AI_Workspace`), place your exported `.t3d` maps inside it, and save the two files below into that directory.

---

2. `CLAUDE.md` (Project Instructions for Claude Code)

Save this exact text as **`CLAUDE.md`** in your workspace root so Claude Code automatically understands UT99 `.t3d` rules and never corrupts your map geometry:

markdown

```
# UT99 (Unreal Engine 1) Level Editing & Debugging Guidelines

## Core Context
You are assisting with Unreal Tournament 1999 (UnrealEd 2) level design, error debugging, and map completion via plain-text `.t3d` (Unreal Text) files.

## Critical `.t3d` Format & Engine Rules
1. **Never overwrite the original `.t3d` file.** Always output modified maps to a new file (e.g., `MapName_fixed.t3d` or `MapName_v2.t3d`).
2. **Coordinate System & Grid Snapping:**
   - UT99 uses Unreal Units (UU). Always align brush vertices and locations to powers of 2 (`1, 2, 4, 8, 16, 32, 64, 128, 256`).
   - Floating-point drift on brush vertices (e.g., `+00128.000122`) causes BSP holes and HOM (Hall of Mirrors) effects. Always snap brush `Vertex` coordinates to clean integers or exact `.000000` values.
   - Maintain strict 6-decimal formatting on vectors if required by existing blocks (`+00128.000000,-00256.000000,+00064.000000`).
3. **CSG Brush Order Matters:**
   - In Unreal Engine 1, CSG operations (`CSG_Subtract`, `CSG_Add`, `CSG_Intersect`, `CSG_Deintersect`) are evaluated sequentially from top to bottom in the `.t3d` file. Never reorder `Class=Brush` actors unless specifically fixing a CSG order bug.
4. **Actor & Event Linking:**
   - `Trigger`, `Dispatcher`, `SpecialEvent`, and `Counter` actors connect to `Mover`, `ThingFactory`, `CreatureFactory`, or `TriggeredTexture` actors via matching `Event` -> `Tag` strings.
   - `Teleporter` actors connect via `URL` matching another teleporter's `Tag`.
5. **Bot Pathing & Gameplay:**
   - `PathNode` actors should generally be spaced 256–512 UU apart with clear line-of-sight and placed ~48 UU above the floor.
   - `PlayerStart` actors require clear space around them (radius ~40 UU, height ~80 UU) so players do not telefrag or spawn stuck in geometry.

## Available MCP Tools (`ut99-mapper`)
Prefer using the `ut99-mapper` MCP tools over manual text editing when auditing large `.t3d` files:
- `audit_t3d_map`: Scans for off-grid vertices, broken Event/Tag pairs, missing asset packages, and actor counts.
- `snap_t3d_vertices`: Automatically snaps brush vertices to a target grid size to eliminate BSP micro-cracks.
- `generate_actor_block`: Generates valid `.t3d` actor text blocks for `PathNode`, `PlayerStart`, `Light`, or weapon/item pickups.
```

Use code with caution.

---

3. `ut99_mcp.py` (Custom Python MCP Server)

Save this script as **`ut99_mcp.py`** in the same folder. It gives Claude Code deterministic tools to inspect maps, find broken triggers, check missing packages, and fix off-grid brush vertices.

python

```
import os
import re
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ut99-mapper")

VERTEX_PATTERN = re.compile(
    r"^(\s*Vertex\s+)([+-]?\d+(?:\.\d+)?),([+-]?\d+(?:\.\d+)?),([+-]?\d+(?:\.\d+)?)\s*$"
)
ACTOR_BEGIN_PATTERN = re.compile(r"^\s*Begin Actor Class=(\S+)\s+Name=(\S+)")
PROP_PATTERN = re.compile(r"^\s*([A-Za-z0-9_]+)=(.+?)\s*$")
ASSET_REF_PATTERN = re.compile(r"(?:Texture|Sound|Mesh)'([^'.]+)\.([^']+)'")


def _format_uu(val: float) -> str:
    sign = "+" if val >= 0 else "-"
    return f"{sign}{abs(val):012.6f}"


@mcp.tool()
def audit_t3d_map(file_path: str, ut99_root_dir: str = "") -> str:
    """
    Audits a UT99 .t3d file for off-grid vertices, broken Event/Tag links,
    Teleporter URLs, actor inventory, and missing asset packages.
    """
    if not os.path.exists(file_path):
        return f"Error: File not found at {file_path}"

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    actors = []
    current_actor = None
    off_grid_vertices = 0
    referenced_packages = set()

    for line_num, line in enumerate(lines, start=1):
        actor_match = ACTOR_BEGIN_PATTERN.match(line)
        if actor_match:
            current_actor = {
                "class": actor_match.group(1),
                "name": actor_match.group(2),
                "line": line_num,
                "props": {},
            }
            continue

        if line.strip() == "End Actor" and current_actor:
            actors.append(current_actor)
            current_actor = None
            continue

        if current_actor:
            prop_match = PROP_PATTERN.match(line)
            if prop_match:
                key, val = prop_match.group(1), prop_match.group(2).strip('"')
                current_actor["props"][key] = val

            v_match = VERTEX_PATTERN.match(line)
            if v_match:
                coords = [float(v_match.group(i)) for i in (2, 3, 4)]
                if any(abs(c - round(c)) > 0.001 for c in coords):
                    off_grid_vertices += 1

        for pkg, _ in ASSET_REF_PATTERN.findall(line):
            referenced_packages.add(pkg)

    # Analyze Events, Tags, and Teleporters
    tags = {}
    events = []
    teleporters = []
    class_counts = {}

    for act in actors:
        cls = act["class"]
        class_counts[cls] = class_counts.get(cls, 0) + 1
        props = act["props"]

        if "Tag" in props:
            tags.setdefault(props["Tag"], []).append(act["name"])
        if "Event" in props:
            events.append((act["name"], cls, props["Event"]))
        if cls == "Teleporter":
            teleporters.append((act["name"], props.get("URL", ""), props.get("Tag", "")))

    unmatched_events = [
        f"{name} ({cls}) -> Event='{ev}' (no matching Tag)"
        for name, cls, ev in events
        if ev not in tags and ev.lower() != "none"
    ]

    broken_teleporters = [
        f"{name} -> URL='{url}' (no matching Teleporter Tag)"
        for name, url, _ in teleporters
        if url and "/" not in url and url not in tags
    ]

    # Check missing asset files if UT99 directory is supplied
    missing_packages = []
    if ut99_root_dir and os.path.isdir(ut99_root_dir):
        existing_files = set()
        for sub in ("Textures", "Sounds", "Music", "System"):
            sub_path = os.path.join(ut99_root_dir, sub)
            if os.path.isdir(sub_path):
                for fname in os.listdir(sub_path):
                    existing_files.add(os.path.splitext(fname)[0].lower())
        for pkg in sorted(referenced_packages):
            if pkg.lower() not in existing_files:
                missing_packages.append(pkg)

    report = [
        f"=== UT99 Map Audit: {os.path.basename(file_path)} ===",
        f"Total Actors: {len(actors)}",
        f"Off-Grid Brush Vertices (floating-point drift): {off_grid_vertices}",
        f"PlayerStarts: {class_counts.get('PlayerStart', 0)} | PathNodes: {class_counts.get('PathNode', 0)} | Lights: {class_counts.get('Light', 0)}",
        "",
        "--- Unmatched Events (Broken Triggers/Movers) ---",
        *(unmatched_events if unmatched_events else ["None found."]),
        "",
        "--- Broken Local Teleporters ---",
        *(broken_teleporters if broken_teleporters else ["None found."]),
    ]

    if ut99_root_dir:
        report.extend([
            "",
            "--- Missing Asset Packages ---",
            *(missing_packages if missing_packages else ["All referenced packages found."]),
        ])

    return "\n".join(report)


@mcp.tool()
def snap_t3d_vertices(input_path: str, output_path: str, grid_size: int = 1) -> str:
    """
    Snaps all brush Vertex coordinates in a .t3d file to the nearest multiple
    of grid_size (e.g., 1, 2, 4, 8, 16) and saves to output_path.
    """
    if not os.path.exists(input_path):
        return f"Error: File not found at {input_path}"
    if grid_size < 1:
        return "Error: grid_size must be >= 1"

    with open(input_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    snapped_count = 0
    new_lines = []

    for line in lines:
        v_match = VERTEX_PATTERN.match(line)
        if v_match:
            prefix = v_match.group(1)
            raw_coords = [float(v_match.group(i)) for i in (2, 3, 4)]
            snapped = [round(c / grid_size) * grid_size for c in raw_coords]
            if any(abs(a - b) > 1e-6 for a, b in zip(raw_coords, snapped)):
                snapped_count += 1
            formatted = ",".join(_format_uu(c) for c in snapped)
            new_lines.append(f"{prefix}{formatted}\n")
        else:
            new_lines.append(line)

    with open(output_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    return f"Saved to {output_path}. Snapped {snapped_count} brush vertices to grid size {grid_size}."


@mcp.tool()
def generate_actor_block(
    actor_class: str,
    actor_name: str,
    x: float,
    y: float,
    z: float,
    tag: str = "",
    event: str = "",
    extra_properties: dict[str, str] | None = None,
) -> str:
    """
    Generates a properly formatted UT99 .t3d Actor block ready to insert before 'End Map'.
    """
    lines = [
        f"Begin Actor Class={actor_class} Name={actor_name}",
        f"    Location=(X={x:.6f},Y={y:.6f},Z={z:.6f})",
    ]
    if tag:
        lines.append(f'    Tag="{tag}"')
    if event:
        lines.append(f'    Event="{event}"')
    if extra_properties:
        for k, v in extra_properties.items():
            lines.append(f"    {k}={v}")
    lines.append("End Actor")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
```

Use code with caution.

---

4. Quick Setup Commands

Open your terminal inside `C:\UT99_AI_Workspace` and run these commands:

1. **Install the MCP Python package:**
    
    bash
    
    ```
    pip install mcp
    ```
    
    Use code with caution.
    
2. **Register the server with Claude Code:**
    
    bash
    
    ```
    claude mcp add ut99-mapper -- python ut99_mcp.py
    ```
    
    Use code with caution.
    
3. **Launch Claude Code:**
    
    bash
    
    ```
    claude
    ```
    
    Use code with caution.
    
    Once inside, you can run prompts like:
    - _"Run `audit_t3d_map` on `DM-BrokenMap.t3d` with my UT99 folder at `C:\UnrealTournament` and tell me what's broken."_
    - _"Inspect `DM-Unfinished.t3d`, list the rooms and missing item/bot path coverage, and generate `PathNode` and `PlayerStart` blocks to finish it."_

Once you run an audit on your maps, share:

- The **error output or audit summary** from your broken map
- What **game mode and theme** the unfinished map is built for (e.g., DM, CTF, Domination)

I can help you troubleshoot specific BSP/actor errors or plan out the remaining layout.