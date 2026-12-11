# UnrealEd 2.2 (469) procedures for the user

Give the user these steps verbatim, numbered, one procedure at a time. UnrealEd is
`C:\UnrealTournament\System\UnrealEd.exe`. Steps marked *(unverified)* have not yet been
checked in this project's UnrealEd build. Confirm them on first use and update this file.

## Open a map without touching the original
1. Start UnrealEd.
2. File > Open, browse to the project's `maps\originals\` (or `output\`) and open the map.
3. **Straight away:** File > Save As. Save into the project's `output\` folder under the new
   name agreed with Claude (e.g. `DM-CyberSpace-FMJ.unr`). From now on you are working on the
   copy.

## Find an actor by name (e.g. Mover6)
1. Edit > Search for Actors *(unverified menu name)*.
2. Type the name (e.g. `Mover6`) and double-click it in the list. It is selected and the views
   jump to it.
3. Press F4 (or right-click > Properties) to see its properties.

## Rebuild after changes
1. Build > Build All. Wait for it to finish (status bar).
2. For bot paths: Build > Build Paths *(unverified, may be inside Build Options)*.
3. File > Save (it is already saved under the new name).

## Paste generated actors (PathNodes, PlayerStarts, items)
1. In the project folder, open the `.t3d` file Claude generated (e.g.
   `work\DM-Escalate-v3\add-pathnodes.t3d`) in Notepad.
2. Ctrl+A, Ctrl+C.
3. In UnrealEd, click in a viewport, then Edit > Paste (Ctrl+V).
4. Check they appear where expected (top view). Tell Claude if they appear shifted.
5. Rebuild (above), then Save.

## Check bot paths
1. In the 3D view's View menu, turn on Show Paths *(unverified name)*.
2. Lines between path nodes = routes bots can use. Red/missing lines around an area mean bots
   cannot reach it. Screenshot it for Claude if unsure.

## Level properties (title, author, player count)
1. View > Level Properties.
2. Expand LevelInfo: set Title, Author, IdealPlayerCount (e.g. `4-12`).
3. Close the window, then Save.

## Screenshot for MapVote / server browser
1. Position the 3D view on a good scene.
2. Have Claude walk through importing a screenshot texture into MyLevel and setting
   LevelInfo > Screenshot *(procedure to be written on first use)*.

## Test play locally
1. Copy the saved map from `output\` into `C:\UnrealTournament\Maps\` **only under its new
   name** (never overwrite an existing map).
2. Start UT > Practice Session > pick the map, add bots, play.
3. Afterwards, tell Claude what you saw (stuck bots, doors not opening, invisible walls).

## Export to T3D (only if Claude asks — `ut99map export` normally does this)
1. File > Export, choose `.t3d`, save into `work\<MapName>\`.
